#!/bin/bash
###############################################################################
# DARWIN Production Stop Script
# Gracefully stops all DARWIN services
###############################################################################

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}🛑 Stopping DARWIN services...${NC}"
echo ""

# Stop backend
echo -e "${YELLOW}Stopping Backend API...${NC}"
pkill -f "uvicorn app.main:app"
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Backend stopped${NC}"
else
    echo -e "${YELLOW}⚠ Backend was not running${NC}"
fi

# Don't stop Docker containers (they can keep running)
echo -e "${GREEN}✓ DARWIN services stopped${NC}"
echo -e "${YELLOW}Note: Docker containers (Redis, Ollama, ChromaDB) are still running${NC}"
echo -e "      To stop them: cd darwin && docker-compose down${NC}"
