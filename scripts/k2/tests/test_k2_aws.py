"""Tests of the topik A EKS tooling (Part 23 v0.5.3, Part 24 §24.13): no cloud command, no AWS SDK, standard library.

  PYTHONUTF8=1 tools/python312/python.exe scripts/k2/tests/run_tests.py scripts/k2/tests/test_k2_aws.py
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import k2lib as L  # noqa: E402

AWS_SCRIPTS = HERE.parent / "aws"
EKSCTL = L.K2_DIR / "aws" / "eksctl-cluster.yaml"
POOLS = ("infra", "sut", "load", "deps")


def _example_env() -> dict:
    env = L.read_env_file(AWS_SCRIPTS / "aws.env.example")
    env.update(L.read_env_file(L.K2_DIR / "versions.env"))
    return env


def _render(**override) -> str:
    env = {**_example_env(), "CLUSTER_AZ_1": "ap-south-1a", "CLUSTER_AZ_2": "ap-south-1b", "NODE_AZ": "ap-south-1a",
           **override}
    keys = ("CLUSTER", "AWS_REGION", "K8S_MINOR", "CLUSTER_AZ_1", "CLUSTER_AZ_2", "NODE_AZ", "AMI_FAMILY",
            "INFRA_TYPE", "SUT_TYPE", "LOAD_TYPE", "DEPS_TYPE")
    return L.render(EKSCTL, **{k: env[k] for k in keys})


def _node_groups(text: str) -> dict:
    """managedNodeGroups as {name: block text} (plain-text split; the file is ours)."""
    body = text.split("managedNodeGroups:", 1)[1]
    groups = {}
    for chunk in re.split(r"\n  - name: ", "\n" + body)[1:]:
        name, _, rest = chunk.partition("\n")
        groups[name.strip()] = rest
    return groups


def test_eksctl_config_has_the_four_gke_pools_in_one_zone():
    env = _example_env()
    text = _render()
    assert f'version: "{env["K8S_MINOR"]}"' in text and env["K8S_MINOR"] == "1.35"   # kind gate-3 minor
    assert env["AWS_REGION"] == "ap-south-1" and "region: ap-south-1" in text         # R25, owner 2026-10-29
    groups = _node_groups(text)
    assert tuple(groups) == POOLS
    types = {"infra": env["INFRA_TYPE"], "sut": env["SUT_TYPE"], "load": env["LOAD_TYPE"], "deps": env["DEPS_TYPE"]}
    for pool, block in groups.items():
        assert f"instanceType: {types[pool]}" in block
        assert f"labels: {{k2-pool: {pool}}}" in block
        assert 'availabilityZones: ["ap-south-1a"]' in block
        assert "amiFamily: Ubuntu2404" in block
        assert "desiredCapacity: 1" in block and "minSize: 0" in block and "maxSize: 1" in block
        tainted = f"{{key: k2-pool, value: {pool}, effect: NoSchedule}}" in block
        assert tainted == (pool != "infra"), pool          # infra = the untainted default pool, as on GKE
    # Same vCPU/memory as the GKE pools (Part 19 §19.3.8), AMD EPYC Milan (m6a).
    assert types == {"infra": "m6a.xlarge", "sut": "m6a.2xlarge", "load": "m6a.large", "deps": "m6a.large"}
    assert env["SUT_TYPE_LARGE"] == "m6a.4xlarge"


def test_eksctl_config_add_ons_nat_and_no_second_metrics_server():
    text = _render()
    assert "gateway: Disable" in text
    assert "disableDefaultAddons: true" in text
    addons = re.findall(r"^  - name: (\S+)$", text.split("\naddons:\n", 1)[1].split("managedNodeGroups:")[0], re.M)
    assert addons == ["vpc-cni", "kube-proxy", "coredns", "aws-ebs-csi-driver"]
    assert "metrics-server" not in text.split("managedNodeGroups:")[0].split("apiVersion:", 1)[1]
    assert 'availabilityZones: ["ap-south-1a", "ap-south-1b"]' in text
    assert "withOIDC: true" in text and "authenticationMode: API_AND_CONFIG_MAP" in text


def test_every_pool_the_manifests_select_exists_on_eks():
    selected = set()
    for path in [*L.TEMPLATES.glob("*.yaml"), *(L.K2_DIR / "base").glob("*.yaml"), *(L.K2_DIR / "helm").glob("*.yaml"),
                 L.K6_FILE]:
        selected |= set(re.findall(r"k2-pool: (\w+)", path.read_text(encoding="utf-8")))
    assert selected and selected <= set(POOLS), selected


def test_render_fails_without_a_value():
    try:
        L.render(EKSCTL, CLUSTER="k2")
    except KeyError:
        return
    raise AssertionError("every placeholder must be filled")


def test_aws_session_config_equals_the_gke_one_except_platform_and_daemonsets():
    gke = json.loads((L.K2_DIR / "k2-config.topik-a.gke.example.json").read_text(encoding="utf-8"))
    aws = json.loads((L.K2_DIR / "k2-config.topik-a.aws.example.json").read_text(encoding="utf-8"))
    assert set(gke) == set(aws)
    differ = {k for k in gke if gke[k] != aws[k]}
    assert differ == {"_comment", "platform", "dq4_allowed_daemonsets"}, differ
    assert aws["platform"] == "eks" and aws["design"] == "topik-a"
    assert all(p.endswith("-") for p in aws["dq4_allowed_daemonsets"])
    assert "prometheus-prometheus-node-exporter-" in aws["dq4_allowed_daemonsets"]


def test_metrics_server_on_eks_is_the_kind_chart_without_insecure_tls():
    def values(name):
        return [ln for ln in (L.K2_DIR / "helm" / name).read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.lstrip().startswith("#")]
    kind, eks = values("metrics-server-kind-values.yaml"), values("metrics-server-eks-values.yaml")
    assert kind == ["args:", "  - --kubelet-insecure-tls", "nodeSelector:", "  k2-pool: infra"]
    assert eks == ["nodeSelector:", "  k2-pool: infra"]
    stack = (HERE.parent / "install-stack.sh").read_text(encoding="utf-8")
    assert "metrics-server-eks-values.yaml" in stack and 'PLATFORM}" == eks && "${DESIGN}" == topik-a' in stack
    assert "METRICS_SERVER_CHART_VERSION" in stack                       # one version for kind and EKS


def test_install_stack_changes_nothing_without_k2_platform():
    stack = (HERE.parent / "install-stack.sh").read_text(encoding="utf-8")
    assert stack.count("prom_extra=(") == 2                              # empty, and set only under eks
    eks_block = stack.split('if [[ "${PLATFORM}" == eks ]]; then', 1)[1].split("fi", 1)[0]
    assert "prom_extra=(--set server.persistentVolume.storageClass=k2-gp3)" in eks_block
    assert '${prom_extra[@]+"${prom_extra[@]}"}' in stack                # expands to nothing when empty


def _unguarded_aws_calls(text: str) -> list:
    """Lines that call aws/eksctl directly, i.e. not through run/capture/record and not behind an APPLY guard."""
    call = re.compile(r"(^|\$\(|&&\s*|\|\|\s*)(aws|eksctl)\s")
    found, guards, in_string, heredoc = [], [], False, None
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if heredoc:                                          # cat > file <<'EOF' ... EOF (JSON policies)
            heredoc = None if line == heredoc else heredoc
            continue
        started_in_string = in_string                        # a multi-line "..." argument of `run ssh` (remote side)
        if len(re.findall(r'(?<!\\)"', raw)) % 2:
            in_string = not in_string
        marker = re.search(r"<<'?(\w+)'?", raw)
        if marker:
            heredoc = marker.group(1)
        if started_in_string or line.startswith("#"):
            continue
        if line.startswith("if "):
            guards.append('"${APPLY}" == "1"' in line)
        elif line == "else" or line.startswith("else "):
            guards[-1] = False
        elif line == "fi" or line.startswith("fi "):
            guards.pop()
        if call.search(line) and not (any(guards) or '"${APPLY}" == "1"' in line):
            found.append((n, line))
    return found


def test_aws_scripts_never_call_aws_in_the_dry_run():
    """common.sh contract. run-campaign-vm.sh runs only on the VM, where the campaign is applied by definition."""
    for path in sorted(AWS_SCRIPTS.glob("*.sh")):
        if path.name in ("common.sh", "run-campaign-vm.sh"):
            continue
        text = path.read_text(encoding="utf-8")
        assert 'source "$(dirname "${BASH_SOURCE[0]}")/common.sh"' in text, path.name
        assert not _unguarded_aws_calls(text), (path.name, _unguarded_aws_calls(text))
    common = (AWS_SCRIPTS / "common.sh").read_text(encoding="utf-8")
    assert 'APPLY="${K2_AWS_APPLY:-0}"' in common


def test_unguarded_aws_call_detector_negative():
    bad = ('run aws eks describe-cluster --name k2\n'
           'id=$(aws ec2 describe-instances)\n'
           'if [[ -f x ]]; then\n  eksctl delete cluster -f c.yaml\nfi\n'
           'if [[ "${APPLY}" == "1" ]]; then\n  d=$(aws ecr describe-images)\nelse\n  aws ecr list-images\nfi\n'
           'run ssh h "set -e;\n  aws eks update-kubeconfig --name k2"\n')
    assert [n for n, _ in _unguarded_aws_calls(bad)] == [2, 4, 9]


def test_aws_env_example_holds_no_private_values():
    env = L.read_env_file(AWS_SCRIPTS / "aws.env.example")
    for key in ("AWS_ACCOUNT_ID", "RUNNER_KEY_NAME", "RUNNER_KEY_FILE", "RUNNER_SSH_CIDR", "CLUSTER_AZ_1",
                "CLUSTER_AZ_2", "NODE_AZ"):
        assert env[key] == "REPLACE_ME", key
    ignored = (L.ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "scripts/k2/aws/aws.env" in ignored


def test_tool_versions_are_pinned_and_checked():
    """S-L3 / BD-7 (2026-10-30): exact versions in the example, eksctl >= 0.201.0, and create-cluster.sh compares."""
    env = L.read_env_file(AWS_SCRIPTS / "aws.env.example")
    assert re.fullmatch(r"\d+\.\d+\.\d+", env["EKSCTL_VERSION"])
    assert re.fullmatch(r"2\.\d+\.\d+", env["AWSCLI_VERSION"])
    assert tuple(int(x) for x in env["EKSCTL_VERSION"].split(".")) >= (0, 201, 0)
    create = (AWS_SCRIPTS / "create-cluster.sh").read_text(encoding="utf-8")
    assert '"${eksctl_ver}" != "${EKSCTL_VERSION}"' in create
    assert '"${aws_ver}" != "aws-cli/${AWSCLI_VERSION} "*' in create


def test_ladder_day_fixes_e1_e10_e11_e15():
    """Part 24 §24.16.9 (2026-11-01): E1 waits for the instance profile and retries run-instances; E10 stops when fewer
    nodes than node groups are Ready; E11 --finish replaces `eksctl create cluster` by the EBS CSI add-on; E15 scales the
    Prometheus server to 0 before the PVC is deleted."""
    runner = (AWS_SCRIPTS / "runner-vm.sh").read_text(encoding="utf-8")
    assert runner.index("aws iam wait instance-profile-exists") < runner.index("aws ec2 run-instances")
    assert "--count 1 && break" in runner and "(( attempt < 5 )) || exit 1" in runner
    create = (AWS_SCRIPTS / "create-cluster.sh").read_text(encoding="utf-8")
    finish = create.index('if [[ "${FINISH}" == "--finish" ]]; then')
    assert finish < create.index("run eksctl create addon") < create.index("run eksctl create cluster")
    assert create.index("run eksctl create cluster") < create.index("run aws eks update-kubeconfig")
    assert create.index("run aws eks update-kubeconfig") < create.index("(( ready < ${#NODEGROUPS[@]} ))")
    delete = (AWS_SCRIPTS / "delete-cluster.sh").read_text(encoding="utf-8")
    assert delete.index("scale deployment prometheus-server --replicas=0") < delete.index("kubectl delete pvc")


def test_campaign_vm_scales_up_only_when_a_node_group_is_below_one():
    """Pilot preparation 2026-11-01 (P1): run-campaign-vm.sh skips scale-up on a new cluster whose node groups are at 1,
    and its node-group list equals NODEGROUPS of common.sh."""
    vm = (AWS_SCRIPTS / "run-campaign-vm.sh").read_text(encoding="utf-8")
    common = (AWS_SCRIPTS / "common.sh").read_text(encoding="utf-8")
    groups = re.search(r"^NODEGROUPS=\(([^)]*)\)", common, re.M).group(1).split()
    assert f"for ng in {' '.join(groups)}; do" in vm
    assert vm.index("nodegroup.scalingConfig.desiredSize") < vm.index('if [[ "${below}" -gt 0 ]]; then')
    assert vm.index('if [[ "${below}" -gt 0 ]]; then') < vm.index("scale-nodegroups.sh up")
