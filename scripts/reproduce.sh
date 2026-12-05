#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
python_bin="${PYTHON:-python}"
run_root="${SIGNRAE_OUTPUT_DIR:-outputs/signrae}"
device="${SIGNRAE_DEVICE:-auto}"
seed="${SIGNRAE_SEED:-0}"

usage() {
    cat <<'EOF'
Usage
  bash scripts/reproduce.sh pretrain [all|jepa|ae]
  bash scripts/reproduce.sh train {phoenix|csl|how2sign|all}
  bash scripts/reproduce.sh evaluate {phoenix|csl|how2sign|all} {val|test}
  bash scripts/reproduce.sh all {phoenix|csl|how2sign|all} {val|test}

Environment
  PYTHON                 Python executable (default: python)
  SIGNRAE_OUTPUT_DIR     run directory (default: outputs/signrae)
  SIGNRAE_DEVICE         auto, cpu or cuda[:index] (default: auto)
  SIGNRAE_SEED           training seed (default: 0)
EOF
}

signrae() {
    "$python_bin" -m methods.signrae "$@"
}

pretrain() {
    case "$1" in
        all|jepa)
            signrae pretrain jepa --out "$run_root/jepa" --device "$device" --seed "$seed"
            ;;
    esac
    case "$1" in
        all|ae)
            signrae pretrain ae --jepa "$run_root/jepa/jepa.pt" --out "$run_root/ae" \
                --device "$device" --seed "$seed"
            ;;
    esac
}

train_dataset() {
    local dataset="$1"
    local ae="$run_root/ae/ae.pt"
    if [[ "$dataset" == csl ]]; then
        signrae train csl_stage1 --ae "$ae" --out "$run_root/csl_stage1" \
            --device "$device" --seed "$seed"
        signrae train csl_stage2 --ae "$run_root/csl_stage1/checkpoints/ae.pt" \
            --flow "$run_root/csl_stage1/checkpoints/model.pt" --out "$run_root/csl" \
            --device "$device" --seed "$seed"
    else
        signrae train "$dataset" --ae "$ae" --out "$run_root/$dataset" \
            --device "$device" --seed "$seed"
    fi
}

evaluate_dataset() {
    local dataset="$1" split="$2" data_name
    local run="$run_root/$dataset"
    case "$dataset" in
        phoenix) data_name=phoenix_smplx ;;
        csl) data_name=csl_smplx ;;
        how2sign) data_name=how2sign_smplx_soke ;;
    esac
    local predictions="$run/predictions-$split.npz"
    signrae predict --run "$run" --split "$split" --out "$predictions" --device "$device"
    (
        local temporary
        temporary=$(mktemp "$run/.metrics-$split.XXXXXX")
        trap 'rm -f "$temporary"' EXIT
        signrae evaluate "$data_name" --split "$split" --predictions "$predictions" \
            --device "$device" > "$temporary"
        mv "$temporary" "$run/metrics-$split.json"
        cat "$run/metrics-$split.json"
    )
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    pretrain)
        [[ $# -le 2 && "${2:-all}" =~ ^(all|jepa|ae)$ ]] || { usage >&2; exit 2; }
        pretrain "${2:-all}"
        exit 0
        ;;
    train|evaluate|all) action="$1" ;;
    *) usage >&2; exit 2 ;;
esac

[[ "${2:-}" =~ ^(all|phoenix|csl|how2sign)$ ]] || { usage >&2; exit 2; }
if [[ "$action" == train ]]; then
    [[ $# -eq 2 ]] || { usage >&2; exit 2; }
else
    [[ $# -eq 3 && "$3" =~ ^(val|test)$ ]] || { usage >&2; exit 2; }
fi
datasets=("$2")
if [[ "$2" == all ]]; then
    datasets=(phoenix csl how2sign)
fi

if [[ "$action" == all ]]; then
    "$python_bin" -m scripts.check_data
    pretrain all
fi
for dataset in "${datasets[@]}"; do
    if [[ "$action" != evaluate ]]; then
        train_dataset "$dataset"
    fi
    if [[ "$action" != train ]]; then
        evaluate_dataset "$dataset" "$3"
    fi
done
