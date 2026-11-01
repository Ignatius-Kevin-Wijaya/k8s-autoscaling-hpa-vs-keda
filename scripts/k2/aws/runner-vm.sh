#!/usr/bin/env bash
# Topik A (Part 23 v0.5.3) — the unattended runner VM (the role of K1's ecommerce-vm and the GKE e2-micro runner,
# Part 19 §19.3.8): EC2 t3.micro, Ubuntu 24.04 LTS, gp3 20 GB, outside the cluster in the default VPC of AWS_REGION,
# SSH only from RUNNER_SSH_CIDR, IMDSv2 only. Dry-run by default; K2_AWS_APPLY=1 executes.
# Usage: scripts/k2/aws/runner-vm.sh create|access|bootstrap|copy|push|fetch|stop|start|delete
#   create     IAM role + instance profile (only what the runner does: read the cluster, scale the node groups),
#              security group, the instance (AMI from Canonical's public SSM parameter)
#   access     EKS access entry for the role (cluster admin, needed for the k6 Jobs, HPAs and Deployments); once per
#              cluster (P2, Part 24 I-13: one cluster for all stages), again only if the cluster is recreated
#   bootstrap  AWS CLI v2 (pinned), kubectl and helm (pinned, checksum-verified), python3 (stdlib is enough), kubeconfig
#   copy       only what the runner needs: infrastructure/k2, scripts/k2, the two service dirs (never Thesis-*.docx,
#              .env*, aws.env, keys or experiment-results*)
#   push DIR.. result directories (k2-config.json, images.env) to ~/e-commerce/ on the runner: the ladder runs there
#              like Part 22 (Part 24 §24.13.11), so a 5-7 h session survives a sleeping laptop or a lost connection
#   fetch NAME LOCAL_PARENT   a result directory back from the runner (end of each ladder/pilot day)
#   stop/start between stages (a stopped instance has no compute and no public IPv4 charge; its volume stays)
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real AWS_ACCOUNT_ID RUNNER_KEY_NAME RUNNER_KEY_FILE RUNNER_SSH_CIDR AWSCLI_VERSION
HELM_VERSION=v4.3.0
KUBECTL_VERSION=v1.35.9   # same client as gate 3 (Part 21 §21.1); checksum-verified from dl.k8s.io
ROLE_ARN="arn:aws:iam::${AWS_ACCOUNT_ID}:role/${RUNNER_VM}"
AMI="resolve:ssm:/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
policy_dir=$(mktemp -d)
trap 'rm -rf "${policy_dir}"' EXIT
cat > "${policy_dir}/trust.json" <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"},
 "Action": "sts:AssumeRole"}]}
EOF
# freetier:GetAccountPlanState: the credit guard of scale-nodegroups.sh up (common.sh); a read action whose only
# resource is "*" (Service Authorization Reference, AWS Free Tier, read 2026-10-30).
cat > "${policy_dir}/runner.json" <<EOF
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow",
 "Action": ["eks:DescribeCluster", "eks:ListNodegroups", "eks:DescribeNodegroup", "eks:UpdateNodegroupConfig"],
 "Resource": ["arn:aws:eks:${AWS_REGION}:${AWS_ACCOUNT_ID}:cluster/${CLUSTER}",
              "arn:aws:eks:${AWS_REGION}:${AWS_ACCOUNT_ID}:nodegroup/${CLUSTER}/*"]},
 {"Effect": "Allow", "Action": "freetier:GetAccountPlanState", "Resource": "*"}]}
EOF

runner_ip() {
  capture runner-public-ip aws ec2 describe-instances --region "${AWS_REGION}" \
    --filters "Name=tag:Name,Values=${RUNNER_VM}" "Name=instance-state-name,Values=running" \
    --query 'Reservations[0].Instances[0].PublicIpAddress' --output text
}
runner_id() {
  capture runner-instance-id aws ec2 describe-instances --region "${AWS_REGION}" \
    --filters "Name=tag:Name,Values=${RUNNER_VM}" "Name=instance-state-name,Values=pending,running,stopping,stopped" \
    --query 'Reservations[0].Instances[0].InstanceId' --output text
}

case "${1:-}" in
  create)
    credit_guard
    run aws iam create-role --role-name "${RUNNER_VM}" --assume-role-policy-document "file://${policy_dir}/trust.json"
    run aws iam put-role-policy --role-name "${RUNNER_VM}" --policy-name "${RUNNER_VM}-eks" \
      --policy-document "file://${policy_dir}/runner.json"
    run aws iam create-instance-profile --instance-profile-name "${RUNNER_VM}"
    run aws iam add-role-to-instance-profile --instance-profile-name "${RUNNER_VM}" --role-name "${RUNNER_VM}"
    sg=$(capture runner-sg-id aws ec2 create-security-group --region "${AWS_REGION}" --group-name "${RUNNER_VM}" \
      --description "k2 runner: SSH from the owner only" --query GroupId --output text)
    run aws ec2 authorize-security-group-ingress --region "${AWS_REGION}" --group-id "${sg}" \
      --protocol tcp --port 22 --cidr "${RUNNER_SSH_CIDR}"
    # E1 (Part 24 §24.14.7, §24.16.9): a new instance profile can stay invisible to EC2 for some seconds (IAM eventual
    # consistency), so run-instances failed with "Invalid IAM Instance Profile name" on 2026-10-30 and 2026-10-31.
    run aws iam wait instance-profile-exists --instance-profile-name "${RUNNER_VM}"
    for attempt in 1 2 3 4 5; do
      run aws ec2 run-instances --region "${AWS_REGION}" --image-id "${AMI}" --instance-type "${RUNNER_TYPE}" \
        --key-name "${RUNNER_KEY_NAME}" --security-group-ids "${sg}" --placement "AvailabilityZone=${NODE_AZ}" \
        --iam-instance-profile "Name=${RUNNER_VM}" --metadata-options HttpTokens=required \
        --block-device-mappings "DeviceName=/dev/sda1,Ebs={VolumeSize=${RUNNER_DISK_GB},VolumeType=gp3,DeleteOnTermination=true}" \
        --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=${RUNNER_VM}}]" --count 1 && break
      (( attempt < 5 )) || exit 1
      echo "run-instances failed (attempt ${attempt}); retrying in 15 s" >&2
      sleep 15
    done
    ;;
  access)
    run aws eks create-access-entry --region "${AWS_REGION}" --cluster-name "${CLUSTER}" --principal-arn "${ROLE_ARN}"
    run aws eks associate-access-policy --region "${AWS_REGION}" --cluster-name "${CLUSTER}" --principal-arn "${ROLE_ARN}" \
      --policy-arn arn:aws:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy --access-scope type=cluster
    ;;
  bootstrap)
    ip=$(runner_ip)
    run ssh -i "${RUNNER_KEY_FILE}" "ubuntu@${ip}" "set -e;
      sudo apt-get update -qq && sudo apt-get install -y -qq python3 python3-numpy unzip curl ca-certificates;
      curl -fsSLo /tmp/awscliv2.zip https://awscli.amazonaws.com/awscli-exe-linux-x86_64-${AWSCLI_VERSION}.zip;
      unzip -q -o /tmp/awscliv2.zip -d /tmp && sudo /tmp/aws/install --update;
      curl -fsSLo /tmp/kubectl https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl;
      curl -fsSLo /tmp/kubectl.sha256 https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl.sha256;
      echo \"\$(cat /tmp/kubectl.sha256)  /tmp/kubectl\" | sha256sum -c -;
      sudo install -m 0755 /tmp/kubectl /usr/local/bin/kubectl;
      curl -fsSLo /tmp/helm.tgz https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz;
      curl -fsSLo /tmp/helm.sha https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz.sha256sum;
      echo \"\$(awk '{print \$1}' /tmp/helm.sha)  /tmp/helm.tgz\" | sha256sum -c -;
      tar xzf /tmp/helm.tgz -C /tmp linux-amd64/helm && sudo install -m 0755 /tmp/linux-amd64/helm /usr/local/bin/helm;
      aws eks update-kubeconfig --region ${AWS_REGION} --name ${CLUSTER};
      aws --version; kubectl version --client; helm version --short; python3 --version; kubectl get nodes"
    ;;
  copy)
    ip=$(runner_ip)
    run ssh -i "${RUNNER_KEY_FILE}" "ubuntu@${ip}" "mkdir -p ~/e-commerce/backend/services"
    run scp -i "${RUNNER_KEY_FILE}" -r "${ROOT}/infrastructure" "${ROOT}/scripts" "ubuntu@${ip}:~/e-commerce/"
    for svc in shipping-rate-service carrier-mock-service; do
      run scp -i "${RUNNER_KEY_FILE}" -r "${ROOT}/backend/services/${svc}" "ubuntu@${ip}:~/e-commerce/backend/services/"
    done
    run ssh -i "${RUNNER_KEY_FILE}" "ubuntu@${ip}" "rm -f ~/e-commerce/scripts/k2/aws/aws.env ~/e-commerce/scripts/k2/gke/gke.env"
    ;;
  push)
    shift
    [[ $# -ge 1 ]] || { echo "usage: runner-vm.sh push DIR..." >&2; exit 1; }
    ip=$(runner_ip)
    run scp -i "${RUNNER_KEY_FILE}" -r "$@" "ubuntu@${ip}:~/e-commerce/"
    ;;
  fetch)
    [[ $# -eq 3 ]] || { echo "usage: runner-vm.sh fetch NAME LOCAL_PARENT" >&2; exit 1; }
    ip=$(runner_ip)
    run scp -i "${RUNNER_KEY_FILE}" -r "ubuntu@${ip}:~/e-commerce/$2" "$3/"
    ;;
  stop) id=$(runner_id); run aws ec2 stop-instances --region "${AWS_REGION}" --instance-ids "${id}" ;;
  start) credit_guard; id=$(runner_id); run aws ec2 start-instances --region "${AWS_REGION}" --instance-ids "${id}" ;;
  delete)
    id=$(runner_id)
    run aws ec2 terminate-instances --region "${AWS_REGION}" --instance-ids "${id}"
    run aws ec2 wait instance-terminated --region "${AWS_REGION}" --instance-ids "${id}"
    run aws ec2 delete-security-group --region "${AWS_REGION}" --group-name "${RUNNER_VM}"
    run aws iam remove-role-from-instance-profile --instance-profile-name "${RUNNER_VM}" --role-name "${RUNNER_VM}"
    run aws iam delete-instance-profile --instance-profile-name "${RUNNER_VM}"
    run aws iam delete-role-policy --role-name "${RUNNER_VM}" --policy-name "${RUNNER_VM}-eks"
    run aws iam delete-role --role-name "${RUNNER_VM}"
    ;;
  *) echo "usage: runner-vm.sh create|access|bootstrap|copy|push|fetch|stop|start|delete" >&2; exit 1 ;;
esac
