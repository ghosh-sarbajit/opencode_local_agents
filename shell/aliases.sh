# qwen server shortcut -> start-qwen38
sqwen() {
    local mode="${1:-}"
    local gpu="${2:-}"

    if [ -z "$mode" ]; then
        echo "Usage:"
        echo "  sqwen <16|8|4> [gpu]    start the server, e.g. sqwen 16 0  (GPU default: 16/8->0, 4->5)"
        echo "  sqwen stop              stop the server"
        echo "  sqwen status            health, model id, GPU pid"
        echo "  DRYRUN=1 sqwen 16 0    print the command instead of launching"
        echo "Env passthrough: PORT=... MAXLEN=... MAXSEQ=... EFFORT=... WAIT=1 FORCE=1 DRYRUN=1"
        return 1
    fi

    if ! command -v start-qwen38 >/dev/null 2>&1; then
        echo "sqwen: start-qwen38 not found on PATH (~/.local/bin)" >&2
        return 127
    fi

    case "$mode" in
        16|8|4|stop|status)
            if [ -n "$gpu" ]; then
                GPU="$gpu" start-qwen38 "$mode"
            else
                start-qwen38 "$mode"
            fi
            ;;
        *)
            echo "sqwen: unknown mode '$mode' (expected 16, 8, 4, stop or status)" >&2
            return 1
            ;;
    esac
}

# qwen3.8 fable-distill server shortcut -> start-qwen38-distill
sqwend() {
    local mode="${1:-}"
    local gpu="${2:-}"

    if [ -z "$mode" ]; then
        echo "Usage:"
        echo "  sqwend <16|8|4> [gpu]   start the server, e.g. sqwend 16 0 (GPU default: 16/8->0, 4->5)"
        echo "  sqwend stop             stop the server"
        echo "  sqwend status           health, model id, GPU pid"
        echo "  DRYRUN=1 sqwend 16 0   print the command instead of launching"
        echo "Env passthrough: PORT=... MAXLEN=... MAXSEQ=... EFFORT=... WAIT=1 FORCE=1 DRYRUN=1"
        return 1
    fi

    if ! command -v start-qwen38-distill >/dev/null 2>&1; then
        echo "sqwend: start-qwen38-distill not found on PATH (~/.local/bin)" >&2
        return 127
    fi

    case "$mode" in
        16|8|4|stop|status)
            if [ -n "$gpu" ]; then
                GPU="$gpu" start-qwen38-distill "$mode"
            else
                start-qwen38-distill "$mode"
            fi
            ;;
        *)
            echo "sqwend: unknown mode '$mode' (expected 16, 8, 4, stop or status)" >&2
            return 1
            ;;
    esac
}

# gemma-4-31B server shortcut -> start-gemma4 (MTP drafter for speculative decoding)
sgemma31b() {
    local mode="${1:-}"
    local gpu="${2:-}"

    if [ -z "$mode" ]; then
        echo "Usage:"
        echo "  sgemma31b <16|8> [gpu]  start the server, e.g. sgemma31b 8 1  (GPU default: 16->0, 8->5)"
        echo "  sgemma31b stop          stop the server"
        echo "  sgemma31b status        health, model id, GPU pid"
        echo "  DRYRUN=1 sgemma31b 8 1  print the command instead of launching"
        echo "Env passthrough: PORT=... MAXLEN=... MAXSEQ=... SPECS=... THINK=0 WAIT=1 FORCE=1 DRYRUN=1"
        return 1
    fi

    if ! command -v start-gemma4 >/dev/null 2>&1; then
        echo "sgemma31b: start-gemma4 not found on PATH (~/.local/bin)" >&2
        return 127
    fi

    case "$mode" in
        16|8|stop|status)
            if [ -n "$gpu" ]; then
                GPU="$gpu" start-gemma4 "$mode"
            else
                start-gemma4 "$mode"
            fi
            ;;
        *)
            echo "sgemma31b: unknown mode '$mode' (expected 16, 8, stop or status)" >&2
            return 1
            ;;
    esac
}

# gemma-4-26B-A4B server shortcut -> start-gemma4 int8 (48G A6000s, MTP drafter)
# 8 = int8 experts (~28 GiB). There is no 16: bf16 26B (~49 GB) does not fit.
sgemma26b() {
    local mode="${1:-}"
    local gpu="${2:-}"

    if [ -z "$mode" ]; then
        echo "Usage:"
        echo "  sgemma26b 8 [gpu]       start the 26B int8 server, e.g. sgemma26b 8 1  (GPU default: 4)"
        echo "  sgemma26b stop          stop the server (shared port 42070 with sgemma31b)"
        echo "  sgemma26b status        health, model id, GPU pid"
        echo "  DRYRUN=1 sgemma26b 8 1  print the command instead of launching"
        echo "Env passthrough: PORT=... MAXLEN=... MAXSEQ=... SPECS=... THINK=1 WAIT=1 FORCE=1 DRYRUN=1"
        return 1
    fi

    if ! command -v start-gemma4 >/dev/null 2>&1; then
        echo "sgemma26b: start-gemma4 not found on PATH (~/.local/bin)" >&2
        return 127
    fi

    case "$mode" in
        8)           start-gemma4 int8 ${gpu:+"$gpu"} ;;
        stop|status) start-gemma4 "$mode" ;;
        *)
            echo "sgemma26b: unknown mode '$mode' (expected 8, stop or status)" >&2
            return 1
            ;;
    esac
}

# opencode: expose the websearch tool (Exa) to all providers, including the
# local vLLM models; without this only the opencode-hosted provider gets it.
export OPENCODE_ENABLE_EXA=1
