#!/usr/bin/env bash
# Topik A (Part 23 v0.5.4 §23.8 langkah 0; Part 24 §24.13.6) — the [BD] checks that need the cluster, recorded for
# gate 1 (owner decision 2026-10-30: at ladder step 0, on the P2 cluster, with stop points). Run from the laptop after
# create-cluster.sh, build-push.sh, install-stack.sh (K2_PLATFORM=eks) and prepull.sh. Read-only. Dry-run by default;
# K2_AWS_APPLY=1 executes.
# Usage: scripts/k2/aws/step0-checks.sh <results-dir>
#   BD-1   metrics-server serves the Metrics API without --kubelet-insecure-tls: APIService Available, `kubectl top
#          nodes`. STOP POINT before ladder step 1 (exit 2): node groups to 0, the owner picks fallback (a) or (b).
#   BD-2   DaemonSet pods on the sut node -> dq4_allowed_daemonsets of k2-config.json before step 1.
#   BD-3, BD-4, BD-8   boot disk, StorageClasses, add-on versions: recorded by create-cluster.sh already.
#   BD-9   tag key of the Prometheus PVC's EBS volume = the filter of delete-cluster.sh (ebs.csi.aws.com/cluster).
#   BD-12  the node role may pull from ECR (an ECR pull policy attached; the eksctl docs imply it, without saying so).
#   BD-5 is the preflight of create-cluster.sh (a stop point there).
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
RESULTS="${1:?usage: step0-checks.sh <results-dir>}"
out="${RESULTS}/step0"
mkdir -p "${out}" "${RESULTS}/private"

# BD-1
record "${out}/bd1-apiservice.json" kubectl get apiservice v1beta1.metrics.k8s.io -o json
avail=$(capture bd1-available kubectl get apiservice v1beta1.metrics.k8s.io \
  -o 'jsonpath={.status.conditions[?(@.type=="Available")].status}')
ms_args=$(capture bd1-args kubectl -n kube-system get deployment metrics-server \
  -o 'jsonpath={.spec.template.spec.containers[0].args}')
record "${out}/bd1-top-nodes.txt" kubectl top nodes
if [[ "${APPLY}" == "1" ]]; then
  if [[ "${avail}" != "True" || "${ms_args}" == *kubelet-insecure-tls* ]]; then
    echo "BD-1 STOP: Metrics API Available=${avail}, args ${ms_args}. Scale the node groups to 0 and ask the owner" \
      "for fallback (a) or (b), Part 24 §24.13.6." >&2
    exit 2
  fi
  echo "BD-1 ok: Metrics API Available, no --kubelet-insecure-tls"
fi

# BD-2
sut_node=$(capture sut-node kubectl get nodes -l k2-pool=sut -o 'jsonpath={.items[0].metadata.name}')
record "${out}/bd2-pods-on-sut.txt" kubectl get pods -A -o wide --field-selector "spec.nodeName=${sut_node}"

# BD-9: the EBS volume(s) behind the monitoring PVCs, found through their PVs (volumeHandle = volume ID), not through a
# tag, since the tag key is what is being checked.
vols=$(capture pvc-volumes kubectl get pv \
  -o 'jsonpath={.items[?(@.spec.claimRef.namespace=="monitoring")].spec.csi.volumeHandle}')
read -ra vol_ids <<< "${vols}"
record "${out}/bd9-pvc-volumes.json" aws ec2 describe-volumes --region "${AWS_REGION}" --volume-ids "${vol_ids[@]}" \
  --query 'Volumes[].{id:VolumeId,az:AvailabilityZone,type:VolumeType,size:Size,tags:Tags}' --output json
if [[ "${APPLY}" == "1" ]]; then
  if grep -q '"ebs.csi.aws.com/cluster"' "${out}/bd9-pvc-volumes.json"; then
    echo "BD-9 ok: tag ebs.csi.aws.com/cluster on the PVC volume"
  else
    echo "BD-9: tag key differs; adjust the volume filter of delete-cluster.sh before the end of the stage" >&2
  fi
fi

# BD-12
role=$(capture node-role aws eks describe-nodegroup --region "${AWS_REGION}" --cluster-name "${CLUSTER}" \
  --nodegroup-name sut --query nodegroup.nodeRole --output text)
record "${RESULTS}/private/bd12-node-role-policies.json" aws iam list-attached-role-policies \
  --role-name "${role##*/}" --output json
if [[ "${APPLY}" == "1" ]]; then
  if grep -qE 'AmazonEC2ContainerRegistry(PullOnly|ReadOnly)' "${RESULTS}/private/bd12-node-role-policies.json"; then
    echo "BD-12 ok: an ECR pull policy is attached to the node role"
  else
    echo "BD-12: no ECR pull policy on the node role; pods will not pull the ECR images (fix before step 1)" >&2
  fi
fi
echo "step-0 [BD] records in ${out} and ${RESULTS}/private"
