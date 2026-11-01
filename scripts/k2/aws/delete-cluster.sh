#!/usr/bin/env bash
# Topik A (Part 23 v0.5.3) — delete the EKS cluster at the end of a stage and check that nothing keeps billing.
# Dry-run by default; K2_AWS_APPLY=1 executes.
# Usage: scripts/k2/aws/delete-cluster.sh <results-dir>     (the directory create-cluster.sh wrote eksctl-cluster.yaml to)
#   1. the Prometheus PVC is deleted first, so the EBS CSI driver deletes its gp3 volume (reclaimPolicy Delete,
#      infrastructure/k2/aws/storageclass-gp3.yaml); a volume left behind by deleting the cluster first would keep
#      billing [P: precaution, eksctl does not document deleting PersistentVolumes]
#   2. eksctl deletes the node groups, add-on roles, the VPC and the control plane (its CloudFormation stacks)
#   3. listings that must come back empty: volumes made by the driver [BD: tag key checked when the first volume
#      exists], eksctl stacks of the cluster, ECR is kept (images of one code state; deleted with --ecr)
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
RESULTS="${1:?usage: delete-cluster.sh <results-dir> [--ecr]}"
cfg="${RESULTS}/eksctl-cluster.yaml"
[[ -f "${cfg}" ]] || { echo "no ${cfg}: run create-cluster.sh first" >&2; exit 1; }
# E15 (Part 24 §24.16.8 D10): with nodes up, the Prometheus server pod still mounts the PVC, and the pvc-protection
# finalizer keeps the PVC (and the wait) open. Scaling the server to 0 first releases it; at 0 nodes this is a no-op,
# and without the stack the deployment is absent, which must not stop the deletion.
run kubectl -n monitoring scale deployment prometheus-server --replicas=0 || true
run kubectl delete pvc --all -n monitoring --wait=true
run eksctl delete cluster -f "${cfg}" --wait
run aws ec2 describe-volumes --region "${AWS_REGION}" --filters "Name=tag:ebs.csi.aws.com/cluster,Values=true" \
  --query 'Volumes[].[VolumeId,State,Size]' --output text
run aws cloudformation list-stacks --region "${AWS_REGION}" \
  --query "StackSummaries[?starts_with(StackName, 'eksctl-${CLUSTER}-') && StackStatus!='DELETE_COMPLETE'].[StackName,StackStatus]" \
  --output text
if [[ "${2:-}" == "--ecr" ]]; then
  for svc in shipping-rate-service carrier-mock-service; do
    run aws ecr delete-repository --region "${AWS_REGION}" --repository-name "${ECR_PREFIX}/${svc}" --force
  done
fi
