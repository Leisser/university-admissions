#!/bin/bash

# Credentials Safety Check Script
# Run this before every commit to ensure no sensitive files are included

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🔒 Checking for sensitive files...${NC}\n"

ERRORS=0
WARNINGS=0

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo -e "${YELLOW}⚠️  Not a git repository. Initializing...${NC}"
    cd /Users/mc/flutterProjects/admission
    if [ ! -d ".git" ]; then
        echo -e "${RED}❌ Not in a git repository. Please run from project root.${NC}"
        exit 1
    fi
fi

# Check for .env files
echo -e "${BLUE}Checking for .env files...${NC}"
ENV_FILES=$(find . -name ".env" -o -name "production.env" -o -name "*.env.local" 2>/dev/null | grep -v node_modules | grep -v ".git")
if [ -n "$ENV_FILES" ]; then
    echo -e "${YELLOW}⚠️  Found .env files (should be in .gitignore):${NC}"
    echo "$ENV_FILES" | while read file; do
        if git check-ignore "$file" > /dev/null 2>&1; then
            echo -e "  ${GREEN}✅ $file (properly ignored)${NC}"
        else
            echo -e "  ${RED}❌ $file (NOT IGNORED - FIX IMMEDIATELY!)${NC}"
            ERRORS=$((ERRORS + 1))
        fi
    done
else
    echo -e "${GREEN}✅ No .env files found${NC}"
fi

# Check for SSL certificates
echo -e "\n${BLUE}Checking for SSL certificates...${NC}"
SSL_FILES=$(find . -name "*.pem" -o -name "*.key" -o -name "*.crt" -o -name "*.cert" 2>/dev/null | grep -v node_modules | grep -v ".git")
if [ -n "$SSL_FILES" ]; then
    echo -e "${YELLOW}⚠️  Found SSL certificate files:${NC}"
    echo "$SSL_FILES" | while read file; do
        if git check-ignore "$file" > /dev/null 2>&1; then
            echo -e "  ${GREEN}✅ $file (properly ignored)${NC}"
        else
            echo -e "  ${RED}❌ $file (NOT IGNORED - FIX IMMEDIATELY!)${NC}"
            ERRORS=$((ERRORS + 1))
        fi
    done
else
    echo -e "${GREEN}✅ No SSL certificate files found${NC}"
fi

# Check for hardcoded passwords in tracked files
echo -e "\n${BLUE}Checking for hardcoded passwords in code...${NC}"
HARDCODED=$(git ls-files | xargs grep -l "password.*=" 2>/dev/null | grep -v ".gitignore" | grep -v "env_example.txt" | head -10 || true)
if [ -n "$HARDCODED" ]; then
    echo -e "${YELLOW}⚠️  Files with 'password' in them (review manually):${NC}"
    echo "$HARDCODED" | while read file; do
        # Check if it's using config() or environment variables
        if grep -q "config\|getenv\|os.environ\|process.env" "$file" 2>/dev/null; then
            echo -e "  ${GREEN}✅ $file (uses environment variables)${NC}"
        else
            echo -e "  ${YELLOW}⚠️  $file (may contain hardcoded password - review)${NC}"
            WARNINGS=$((WARNINGS + 1))
        fi
    done
else
    echo -e "${GREEN}✅ No obvious hardcoded passwords found${NC}"
fi

# Check what's staged for commit
echo -e "\n${BLUE}Checking staged files...${NC}"
STAGED=$(git diff --cached --name-only 2>/dev/null || true)
if [ -n "$STAGED" ]; then
    SENSITIVE_STAGED=$(echo "$STAGED" | grep -E "\.env$|production\.env|\.pem$|\.key$|ssl/|secrets/|credentials/" || true)
    if [ -n "$SENSITIVE_STAGED" ]; then
        echo -e "${RED}❌ SENSITIVE FILES STAGED FOR COMMIT:${NC}"
        echo "$SENSITIVE_STAGED" | while read file; do
            echo -e "  ${RED}❌ $file${NC}"
            ERRORS=$((ERRORS + 1))
        done
        echo -e "\n${RED}🚨 STOP! Do not commit these files!${NC}"
        echo -e "${YELLOW}Run: git reset HEAD <file> to unstage${NC}"
    else
        echo -e "${GREEN}✅ No sensitive files staged${NC}"
    fi
else
    echo -e "${GREEN}✅ No files staged${NC}"
fi

# Check .gitignore
echo -e "\n${BLUE}Checking .gitignore configuration...${NC}"
if [ -f ".gitignore" ]; then
    if grep -q "production.env" .gitignore 2>/dev/null; then
        echo -e "${GREEN}✅ production.env is in .gitignore${NC}"
    else
        echo -e "${RED}❌ production.env NOT in .gitignore${NC}"
        ERRORS=$((ERRORS + 1))
    fi
    
    if grep -q "\.env" .gitignore 2>/dev/null; then
        echo -e "${GREEN}✅ .env files are in .gitignore${NC}"
    else
        echo -e "${RED}❌ .env files NOT in .gitignore${NC}"
        ERRORS=$((ERRORS + 1))
    fi
    
    if grep -q "\.pem\|\.key" .gitignore 2>/dev/null; then
        echo -e "${GREEN}✅ SSL certificates are in .gitignore${NC}"
    else
        echo -e "${YELLOW}⚠️  SSL certificates may not be fully ignored${NC}"
        WARNINGS=$((WARNINGS + 1))
    fi
else
    echo -e "${RED}❌ No .gitignore file found!${NC}"
    ERRORS=$((ERRORS + 1))
fi

# Summary
echo -e "\n${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✅ All checks passed! Safe to commit.${NC}"
    exit 0
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠️  $WARNINGS warning(s) found. Review before committing.${NC}"
    exit 0
else
    echo -e "${RED}❌ $ERRORS error(s) found. DO NOT COMMIT!${NC}"
    echo -e "${YELLOW}⚠️  $WARNINGS warning(s) found.${NC}"
    echo -e "\n${BLUE}Fix the issues above before committing.${NC}"
    exit 1
fi


