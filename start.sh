#!/usr/bin/env bash
# ============================================================
# 投资组合管理系统 — 一键启动脚本
# 项目在 Windows 下，通过 WSL bash 调用 Windows 原生程序
#
# 用法: ./start.sh          (启动)
#       ./start.sh stop     (停止)
#       ./start.sh restart  (重启)
#       ./start.sh status   (查看状态)
# ============================================================

set -euo pipefail

# ---------- 路径 ----------
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
WIN_DIR="$(echo "$PROJECT_DIR" | sed 's|/mnt/\([a-z]\)/|\U\1:/|; s|/|\\|g')"

PID_DIR="$PROJECT_DIR/.pids"
LOG_DIR="$PROJECT_DIR/logs"
BACKEND_LOG="$LOG_DIR/backend.log"
BACKEND_ERR="$LOG_DIR/backend_err.log"
BACKEND_PORT=8000
FRONTEND_PORT=5173

# ---------- 颜色 ----------
G='\033[0;32m'; Y='\033[1;33m'; C='\033[0;36m'; R='\033[0;31m'; N='\033[0m'
info()  { echo -e "${C}[INFO]${N} $*"; }
ok()    { echo -e "${G}[OK]${N}   $*"; }
warn()  { echo -e "${Y}[WARN]${N} $*"; }
fail()  { echo -e "${R}[FAIL]${N} $*"; }

# ---------- 工具函数 ----------
# 通过端口查 Windows PID
pid_by_port() {
    cmd.exe /c "netstat -ano | findstr :$1 | findstr LISTENING" 2>/dev/null | head -1 | awk '{print $NF}' | tr -d '\r\n'
}

# 杀 Windows 进程
kill_pid() {
    [ -n "$1" ] && cmd.exe /c "taskkill /PID $1 /F" >/dev/null 2>&1
}

# ---------- 初始化 ----------
init() {
    mkdir -p "$PID_DIR" "$LOG_DIR" "$PROJECT_DIR/data/cache"
    # Python 依赖
    if [ ! -f "$PROJECT_DIR/.deps_installed" ] || [ "$PROJECT_DIR/requirements.txt" -nt "$PROJECT_DIR/.deps_installed" ]; then
        info "安装 Python 依赖..."
        cmd.exe /c "cd /d $WIN_DIR && pip install -q -r requirements.txt" 2>/dev/null
        touch "$PROJECT_DIR/.deps_installed"
    fi
    # Node 依赖
    if [ ! -d "$PROJECT_DIR/web/node_modules/vite" ]; then
        info "安装 Node 依赖..."
        cmd.exe /c "cd /d ${WIN_DIR}\\web && npm install --loglevel=error" 2>/dev/null
    fi
    # 数据库
    if [ ! -f "$PROJECT_DIR/data/portfolio.db" ]; then
        info "初始化数据库..."
        cmd.exe /c "cd /d $WIN_DIR && python -c \"import sys; sys.path.insert(0,'.'); from app.db.init import init_db; init_db()\"" 2>/dev/null
    fi
}

# ---------- 启动 ----------
start_all() {
    echo ""
    echo -e "${C}=== 投资组合管理系统 — 启动 ===${N}"

    init

    # 后端
    local bpid=$(pid_by_port $BACKEND_PORT)
    if [ -n "$bpid" ]; then
        warn "后端已在运行 (PID: $bpid)"
    else
        info "启动后端 (:$BACKEND_PORT)..."
        # nohup + & 让 WSL bash 不阻塞等待
        nohup cmd.exe /c "cd /d $WIN_DIR && start /B python -m uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT" >/dev/null 2>&1 &
        sleep 2
        # 等后端就绪
        for i in $(seq 1 20); do
            bpid=$(pid_by_port $BACKEND_PORT)
            [ -n "$bpid" ] && break
            sleep 1
        done
        bpid=$(pid_by_port $BACKEND_PORT)
        if [ -n "$bpid" ]; then
            ok "后端启动成功 (PID: $bpid, http://localhost:$BACKEND_PORT)"
        else
            fail "后端启动失败，查看 $BACKEND_ERR"
            tail -10 "$BACKEND_ERR" 2>/dev/null
            return 1
        fi
    fi

    # 前端
    local fpid=$(pid_by_port $FRONTEND_PORT)
    if [ -n "$fpid" ]; then
        warn "前端已在运行 (PID: $fpid)"
    else
        info "启动前端 (:$FRONTEND_PORT)..."
        nohup cmd.exe /c "cd /d ${WIN_DIR}\\web && start /B npx vite --host 0.0.0.0 --port $FRONTEND_PORT" >/dev/null 2>&1 &
        sleep 3
        # 等前端就绪（Vite 启动较慢，给30秒）
        for i in $(seq 1 30); do
            fpid=$(pid_by_port $FRONTEND_PORT)
            [ -n "$fpid" ] && break
            sleep 1
        done
        if [ -n "$fpid" ]; then
            ok "前端启动成功 (PID: $fpid, http://localhost:$FRONTEND_PORT)"
        else
            fail "前端启动失败"
            return 1
        fi
    fi

    echo ""
    echo -e "${G}=== 全部启动完成 ===${N}"
    echo -e "  前端:    ${C}http://localhost:$FRONTEND_PORT${N}"
    echo -e "  后端:    ${C}http://localhost:$BACKEND_PORT${N}"
    echo -e "  API文档: ${C}http://localhost:$BACKEND_PORT/docs${N}"
    echo -e "  停止:    ${C}./start.sh stop${N}"
    echo ""
}

# ---------- 停止 ----------
stop_all() {
    echo ""
    echo -e "${Y}=== 投资组合管理系统 — 停止 ===${N}"
    local bpid=$(pid_by_port $BACKEND_PORT)
    local fpid=$(pid_by_port $FRONTEND_PORT)

    if [ -n "$bpid" ]; then
        info "停止后端 (PID: $bpid)..."
        kill_pid "$bpid"
        ok "后端已停止"
    else
        warn "后端未在运行"
    fi

    if [ -n "$fpid" ]; then
        info "停止前端 (PID: $fpid)..."
        kill_pid "$fpid"
        # vite 可能还有子进程
        sleep 1
        local fpid2=$(pid_by_port $FRONTEND_PORT)
        [ -n "$fpid2" ] && kill_pid "$fpid2"
        ok "前端已停止"
    else
        warn "前端未在运行"
    fi

    rm -f "$PID_DIR"/*.pid
    echo ""
    ok "全部停止"
    echo ""
}

# ---------- 状态 ----------
show_status() {
    echo ""
    local bpid=$(pid_by_port $BACKEND_PORT)
    local fpid=$(pid_by_port $FRONTEND_PORT)

    if [ -n "$bpid" ]; then
        local health=$(curl -sf "http://localhost:$BACKEND_PORT/health" 2>/dev/null || echo 'unreachable')
        echo -e "  后端: ${G}运行中${N} (PID: $bpid) — $health"
    else
        echo -e "  后端: ${R}未运行${N}"
    fi

    if [ -n "$fpid" ]; then
        echo -e "  前端: ${G}运行中${N} (PID: $fpid)"
    else
        echo -e "  前端: ${R}未运行${N}"
    fi
    echo ""
}

# ---------- 主入口 ----------
case "${1:-start}" in
    start)   start_all ;;
    stop)    stop_all ;;
    restart) stop_all; sleep 2; start_all ;;
    status)  show_status ;;
    log)     tail -50 "${2:-$BACKEND_LOG}" 2>/dev/null || warn "无日志" ;;
    *)
        echo "用法: $0 {start|stop|restart|status|log [日志文件]}"
        exit 1 ;;
esac
