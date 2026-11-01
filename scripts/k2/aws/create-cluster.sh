#!/usr/bin/env bash
# Topik A (Part 23 v0.5.3) — create the EKS cluster and its four managed node groups with eksctl, then record what was
# created for gate 1. Dry-run by default (renders the eksctl config and prints the commands); K2_AWS_APPLY=1 executes.
# Usage: scripts/k2/aws/create-cluster.sh <results-dir> [--finish]
#   --finish: eksctl stopped after deploying the node-group stacks (its StackCreateComplete waiter timed out, Part 24
#   §24.16.8 D6, E11), so it never created the aws-ebs-csi-driver add-on or the kubeconfig. --finish skips `eksctl create
#   cluster` and runs the rest with the commands used on 2026-10-31.
#
# The config is infrastructure/k2/aws/eksctl-cluster.yaml (basis per line in its header and Part 24 §24.13). One cluster
# for all stages (P2, owner 2026-10-30, Part 24 I-13): created once before the ladder, node groups at 0 between stages
# (scale-nodegroups.sh), deleted after the campaign (delete-cluster.sh). The EKS control plane is billed per hour
# without a free tier (EKS pricing page, read 2026-10-29), also at 0 nodes. EKS always creates a cluster on the latest
# platform version of the minor and upgrades platform versions itself ("You cannot change the platform version",
# EKS "platform versions", read 2026-10-29): the server version is recorded here and per run (DQ8 stops a session on a
# change, Part 19 §19.3.11).
# Gate-1 records go to <results>/private/: they contain the account ID (ARNs) and are never published; gate 1 copies
# the versions out of them.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real AWS_ACCOUNT_ID CLUSTER_AZ_1 CLUSTER_AZ_2 NODE_AZ EKSCTL_VERSION AWSCLI_VERSION
RESULTS="${1:?usage: create-cluster.sh <results-dir> [--finish]}"
FINISH="${2:-}"
credit_guard
mkdir -p "${RESULTS}/private"
cfg="${RESULTS}/eksctl-cluster.yaml"
render_cluster_config > "${cfg}"
echo "eksctl config written to ${cfg}"

# Preflight, read-only: the pinned tool versions (S-L3, BD-7), the m6a sizes in NODE_AZ, the On-Demand Standard vCPU
# quota (L-1216C47A: 16 vCPU of node groups + 2 of the runner, 26 with SUT_TYPE_LARGE; Part 23 §23.12 butir 3).
eksctl_ver=$(capture eksctl-version eksctl version)
if [[ "${APPLY}" == "1" && "${eksctl_ver}" != "${EKSCTL_VERSION}" ]]; then
  echo "eksctl ${eksctl_ver} is not the pinned ${EKSCTL_VERSION} (aws.env, S-L3)" >&2
  exit 1
fi
aws_ver=$(capture aws-version aws --version)
if [[ "${APPLY}" == "1" && "${aws_ver}" != "aws-cli/${AWSCLI_VERSION} "* ]]; then
  echo "${aws_ver} is not the pinned AWS CLI ${AWSCLI_VERSION} (aws.env, S-L3)" >&2
  exit 1
fi
run aws ec2 describe-instance-type-offerings --region "${AWS_REGION}" --location-type availability-zone \
  --filters "Name=location,Values=${NODE_AZ}" \
  "Name=instance-type,Values=${INFRA_TYPE},${SUT_TYPE},${SUT_TYPE_LARGE},${LOAD_TYPE},${DEPS_TYPE}" \
  --query 'InstanceTypeOfferings[].InstanceType' --output text
run aws service-quotas get-service-quota --region "${AWS_REGION}" --service-code ec2 --quota-code L-1216C47A \
  --query 'Quota.Value' --output text

if [[ "${FINISH}" == "--finish" ]]; then
  if [[ "${APPLY}" == "1" ]] && aws eks describe-addon --region "${AWS_REGION}" --cluster-name "${CLUSTER}" \
       --addon-name aws-ebs-csi-driver > /dev/null 2>&1; then
    echo "aws-ebs-csi-driver already exists"
  else
    run eksctl create addon --cluster "${CLUSTER}" --region "${AWS_REGION}" --name aws-ebs-csi-driver --wait
  fi
else
  run eksctl create cluster -f "${cfg}"
fi
run aws eks update-kubeconfig --region "${AWS_REGION}" --name "${CLUSTER}"

# E10 (Part 24 §24.16.9, D5): a node whose cloud-init cannot reach IMDS never joins the cluster; the managed node group
# does not replace it (nodeRepairConfig off) and its EC2 status checks stay ok. Stop with that evidence; terminating the
# instance (its Auto Scaling group then launches a new one) needs the owner's word.
if [[ "${APPLY}" == "1" ]]; then
  ready=$(kubectl get nodes --no-headers | awk '$2 == "Ready"' | wc -l)
  if (( ready < ${#NODEGROUPS[@]} )); then
    echo "only ${ready} of ${#NODEGROUPS[@]} nodes are Ready: read 'aws ec2 get-console-output' of the missing node;" \
      "terminate it only with the owner's word, then run this script again with --finish" >&2
    exit 2
  fi
fi

# Gate-1 records: control plane (version, platform version, upgrade policy), node groups (AMI release, disk size,
# repair config), add-on versions, nodes (kernel, OS image, kubelet), StorageClasses.
record "${RESULTS}/private/eks-cluster.json" aws eks describe-cluster --region "${AWS_REGION}" --name "${CLUSTER}" --output json
for ng in "${NODEGROUPS[@]}"; do
  record "${RESULTS}/private/eks-nodegroup-${ng}.json" aws eks describe-nodegroup --region "${AWS_REGION}" \
    --cluster-name "${CLUSTER}" --nodegroup-name "${ng}" --output json
done
for addon in vpc-cni kube-proxy coredns aws-ebs-csi-driver; do
  record "${RESULTS}/private/eks-addon-${addon}.json" aws eks describe-addon --region "${AWS_REGION}" \
    --cluster-name "${CLUSTER}" --addon-name "${addon}" --output json
done
record "${RESULTS}/eks-nodes.json" kubectl get nodes -o json
record "${RESULTS}/eks-version.json" kubectl version -o json
record "${RESULTS}/eks-storageclasses.json" kubectl get storageclass -o json
