#!/bin/bash
# ─────────────────────────────────────────────────────────
# HCLTech Employee ChatBot — Setup & Run Script
# ─────────────────────────────────────────────────────────
set -e

BLUE='\033[0;34m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'

echo -e "${BLUE}"
echo "  ██╗  ██╗ ██████╗██╗  ████████╗███████╗ ██████╗██╗  ██╗"
echo "  ██║  ██║██╔════╝██║  ╚══██╔══╝██╔════╝██╔════╝██║  ██║"
echo "  ███████║██║     ██║     ██║   █████╗  ██║     ███████║"
echo "  ██╔══██║██║     ██║     ██║   ██╔══╝  ██║     ██╔══██║"
echo "  ██║  ██║╚██████╗███████╗██║   ███████╗╚██████╗██║  ██║"
echo "  ╚═╝  ╚═╝ ╚═════╝╚══════╝╚═╝   ╚══════╝ ╚═════╝╚═╝  ╚═╝"
echo -e "${NC}"
echo -e "${GREEN}  Employee ChatBot — AI-Powered HR & IT Assist${NC}"
echo "  ────────────────────────────────────────────────────"

MODE=${1:-"all"}

setup() {
    echo -e "\n${YELLOW}[1/3] Installing dependencies...${NC}"
    pip install flask flask-cors streamlit plotly vaderSentiment requests python-dotenv --quiet
    echo -e "${GREEN}✅ Core dependencies installed${NC}"

    echo -e "\n${YELLOW}[2/3] Initializing database...${NC}"
    cd backend && python -c "from database import init_db; init_db(); print('✅ Database ready')" && cd ..

    echo -e "\n${YELLOW}[3/3] Setup complete!${NC}"
    echo ""
    echo -e "${GREEN}Run the app:${NC}"
    echo "  bash run.sh flask     → Start Flask backend (port 5000)"
    echo "  bash run.sh frontend  → Start Streamlit UI (port 8501)"
    echo "  bash run.sh all       → Start both (recommended)"
}

run_flask() {
    echo -e "${GREEN}🚀 Starting Flask backend on http://localhost:5000${NC}"
    cd backend && python app.py
}

run_frontend() {
    echo -e "${GREEN}🎨 Starting Streamlit frontend on http://localhost:8501${NC}"
    cd frontend && streamlit run app.py \
        --server.port 8501 \
        --server.headless true \
        --theme.base light \
        --theme.primaryColor "#005BAA" \
        --theme.backgroundColor "#F0F4F8" \
        --theme.secondaryBackgroundColor "#FFFFFF" \
        --theme.textColor "#0D1B2A"
}

run_all() {
    echo -e "${GREEN}🚀 Starting HCLTech Employee ChatBot...${NC}"
    cd backend && python -c "from database import init_db; init_db()" && cd ..
    cd backend && python app.py &
    FLASK_PID=$!
    sleep 2
    cd frontend && streamlit run app.py \
        --server.port 8501 \
        --theme.base light \
        --theme.primaryColor "#005BAA" &
    STREAM_PID=$!
    echo ""
    echo -e "${GREEN}  ✅ Flask backend:  http://localhost:5000${NC}"
    echo -e "${GREEN}  ✅ Chat interface: http://localhost:8501${NC}"
    echo ""
    echo -e "${YELLOW}  Demo logins:${NC}"
    echo "  👤 Employee: aarav.sharma / pass123"
    echo "  🔑 Admin:    admin / admin123"
    echo "  🌱 New hire: demo / demo"
    echo ""
    echo "  Press Ctrl+C to stop all services"
    trap "kill $FLASK_PID $STREAM_PID 2>/dev/null" EXIT
    wait
}

case "$MODE" in
    setup)    setup ;;
    flask)    run_flask ;;
    frontend) run_frontend ;;
    all|"")   run_all ;;
    *)        echo "Usage: bash run.sh [setup|flask|frontend|all]" ;;
esac
