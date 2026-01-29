#!/bin/bash

# prepare_for_github.sh
# Script to help prepare your repository for GitHub publishing

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   GitHub Publishing Preparation Script              ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════╝${NC}"
echo ""

# Function to check for issues
check_sensitive_data() {
    echo -e "${YELLOW}🔍 Checking for sensitive data...${NC}"
    
    # Check for common secrets patterns
    if grep -rI "password\s*=\|api_key\s*=\|secret\s*=\|token\s*=" --include="*.py" --include="*.md" --exclude-dir=venv --exclude-dir=.venv .; then
        echo -e "${RED}❌ Found potential secrets! Review and remove before publishing.${NC}"
        return 1
    else
        echo -e "${GREEN}✅ No obvious secrets found${NC}"
    fi
    
    # Check for .env files (should only have .env.example)
    if find . -name ".env" -not -path "*/venv/*" -not -path "*/.venv/*" | grep -q .; then
        echo -e "${RED}❌ Found .env file(s)! Remove or add to .gitignore${NC}"
        find . -name ".env" -not -path "*/venv/*"
        return 1
    else
        echo -e "${GREEN}✅ No .env files found (good!)${NC}"
    fi
}

check_personal_paths() {
    echo -e "${YELLOW}🔍 Checking for personal paths...${NC}"
    
    if grep -rI "/Users/\|C:\\\Users" --include="*.py" --include="*.md" --exclude-dir=venv --exclude-dir=.venv . | grep -v "PUBLISH_CHECKLIST\|prepare_for_github"; then
        echo -e "${RED}❌ Found personal paths! Replace with relative paths.${NC}"
        return 1
    else
        echo -e "${GREEN}✅ No personal paths found${NC}"
    fi
}

check_placeholder_urls() {
    echo -e "${YELLOW}🔍 Checking for placeholder URLs...${NC}"
    
    if grep -rI "YOUR_USERNAME\|your-email@example.com" --include="*.md" --exclude-dir=venv --exclude-dir=.venv .; then
        echo -e "${YELLOW}⚠️  Found placeholder URLs. Update with your actual information:${NC}"
        echo -e "   Run: ${BLUE}find . -type f -name '*.md' -exec sed -i '' 's/YOUR_USERNAME/your-github-username/g' {} +${NC}"
        return 1
    else
        echo -e "${GREEN}✅ No placeholder URLs found${NC}"
    fi
}

check_todos() {
    echo -e "${YELLOW}🔍 Checking for TODO markers...${NC}"
    
    TODO_COUNT=$(grep -rI "TODO\|FIXME\|XXX" --include="*.py" --include="*.md" --exclude-dir=venv --exclude-dir=.venv . 2>/dev/null | wc -l || echo 0)
    
    if [ "$TODO_COUNT" -gt 0 ]; then
        echo -e "${YELLOW}⚠️  Found $TODO_COUNT TODO/FIXME markers${NC}"
        echo -e "   Review and resolve before publishing (or leave if intentional)"
    else
        echo -e "${GREEN}✅ No TODO markers found${NC}"
    fi
}

check_tests() {
    echo -e "${YELLOW}🧪 Running tests...${NC}"
    
    if command -v pytest &> /dev/null; then
        if pytest --tb=short 2>&1 | tail -20; then
            echo -e "${GREEN}✅ Tests passed${NC}"
        else
            echo -e "${RED}❌ Tests failed! Fix before publishing.${NC}"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠️  pytest not found, skipping tests${NC}"
    fi
}

check_code_quality() {
    echo -e "${YELLOW}🎨 Checking code quality...${NC}"
    
    if command -v ruff &> /dev/null; then
        if ruff check . --quiet; then
            echo -e "${GREEN}✅ Ruff checks passed${NC}"
        else
            echo -e "${YELLOW}⚠️  Ruff found issues. Run: ${BLUE}ruff check . --fix${NC}"
        fi
    else
        echo -e "${YELLOW}⚠️  ruff not found, skipping linting${NC}"
    fi
}

clean_cache_files() {
    echo -e "${YELLOW}🧹 Cleaning cache files...${NC}"
    
    # Remove Python cache
    find . -type d -name "__pycache__" -not -path "*/venv/*" -not -path "*/.venv/*" -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete 2>/dev/null || true
    find . -type d -name ".pytest_cache" -not -path "*/venv/*" -exec rm -rf {} + 2>/dev/null || true
    
    # Remove OS files
    find . -type f -name ".DS_Store" -delete 2>/dev/null || true
    
    # Remove backup files
    find . -type f -name "*.bak" -delete 2>/dev/null || true
    find . -type f -name "*.tmp" -delete 2>/dev/null || true
    
    echo -e "${GREEN}✅ Cache files cleaned${NC}"
}

verify_gitignore() {
    echo -e "${YELLOW}🔍 Verifying .gitignore...${NC}"
    
    if [ -f .gitignore ]; then
        REQUIRED_ENTRIES=(".env" "__pycache__" "*.pyc" ".venv" "venv/" ".DS_Store")
        MISSING=0
        
        for entry in "${REQUIRED_ENTRIES[@]}"; do
            if ! grep -q "$entry" .gitignore; then
                echo -e "${RED}❌ Missing in .gitignore: $entry${NC}"
                MISSING=1
            fi
        done
        
        if [ $MISSING -eq 0 ]; then
            echo -e "${GREEN}✅ .gitignore looks good${NC}"
        fi
    else
        echo -e "${RED}❌ .gitignore not found!${NC}"
        return 1
    fi
}

check_documentation() {
    echo -e "${YELLOW}📚 Checking documentation...${NC}"
    
    REQUIRED_DOCS=("README.md" "LICENSE" "CONTRIBUTING.md")
    MISSING_DOCS=0
    
    for doc in "${REQUIRED_DOCS[@]}"; do
        if [ ! -f "$doc" ]; then
            echo -e "${RED}❌ Missing: $doc${NC}"
            MISSING_DOCS=1
        else
            echo -e "${GREEN}✅ Found: $doc${NC}"
        fi
    done
    
    if [ $MISSING_DOCS -ne 0 ]; then
        return 1
    fi
}

# Main execution
main() {
    echo -e "${BLUE}Starting repository checks...${NC}"
    echo ""
    
    ERRORS=0
    
    # Run all checks
    check_sensitive_data || ERRORS=$((ERRORS + 1))
    echo ""
    
    check_personal_paths || ERRORS=$((ERRORS + 1))
    echo ""
    
    check_placeholder_urls || ERRORS=$((ERRORS + 1))
    echo ""
    
    check_todos
    echo ""
    
    verify_gitignore || ERRORS=$((ERRORS + 1))
    echo ""
    
    check_documentation || ERRORS=$((ERRORS + 1))
    echo ""
    
    clean_cache_files
    echo ""
    
    check_code_quality
    echo ""
    
    check_tests || ERRORS=$((ERRORS + 1))
    echo ""
    
    # Final summary
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    if [ $ERRORS -eq 0 ]; then
        echo -e "${GREEN}✨ All checks passed! Your repository is ready for GitHub!${NC}"
        echo ""
        echo -e "${BLUE}Next steps:${NC}"
        echo -e "1. Review PUBLISH_CHECKLIST.md for final manual checks"
        echo -e "2. Create a new repository on GitHub"
        echo -e "3. Push your code:"
        echo -e "   ${BLUE}git init${NC}"
        echo -e "   ${BLUE}git add .${NC}"
        echo -e "   ${BLUE}git commit -m 'feat: initial commit'${NC}"
        echo -e "   ${BLUE}git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git${NC}"
        echo -e "   ${BLUE}git branch -M main${NC}"
        echo -e "   ${BLUE}git push -u origin main${NC}"
    else
        echo -e "${RED}❌ Found $ERRORS issue(s). Please fix before publishing.${NC}"
        echo -e "${YELLOW}Review the output above and resolve all issues.${NC}"
        exit 1
    fi
}

# Run main function
main
