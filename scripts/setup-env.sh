#!/bin/bash
# =============================================================================
# Environment Setup Script
# =============================================================================
# This script loads environment variables and validates the configuration

set -e

ENV_FILE="${1:-.env}"

# Check if .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo "❌ Environment file '$ENV_FILE' not found!"
    echo "📋 Please copy .env.example to .env and configure your values:"
    echo "   cp .env.example .env"
    echo "   # Then edit .env with your actual values"
    exit 1
fi

# Load environment variables
echo "📂 Loading environment variables from $ENV_FILE..."
export $(grep -v '^#' $ENV_FILE | grep -v '^$' | xargs)

# Validate required variables
REQUIRED_VARS=(
    "CLAUDE_API_KEY"
    "JWT_SECRET_KEY"
    "ENVIRONMENT"
)

MISSING_VARS=()

echo "🔍 Validating required environment variables..."

for var in "${REQUIRED_VARS[@]}"; do
    if [ -z "${!var}" ] || [ "${!var}" = "your-"* ] || [ "${!var}" = "change-this"* ]; then
        MISSING_VARS+=("$var")
    fi
done

# Check optional but important variables
IMPORTANT_VARS=(
    "AZURE_OPENAI_API_KEY"
    "AZURE_SEARCH_API_KEY"
)

MISSING_IMPORTANT=()

for var in "${IMPORTANT_VARS[@]}"; do
    if [ -z "${!var}" ] || [ "${!var}" = "your-"* ]; then
        MISSING_IMPORTANT+=("$var")
    fi
done

# Report results
if [ ${#MISSING_VARS[@]} -eq 0 ]; then
    echo "✅ All required environment variables are set"
else
    echo "❌ Missing or invalid required environment variables:"
    for var in "${MISSING_VARS[@]}"; do
        echo "   - $var"
    done
    echo ""
    echo "💡 Please update your .env file with real values"
    exit 1
fi

if [ ${#MISSING_IMPORTANT[@]} -gt 0 ]; then
    echo "⚠️  Missing important (but optional) environment variables:"
    for var in "${MISSING_IMPORTANT[@]}"; do
        echo "   - $var"
    done
    echo "💡 The system will work but with limited functionality"
fi

# Show configuration summary
echo ""
echo "🎯 Configuration Summary:"
echo "   Environment: $ENVIRONMENT"
echo "   Authentication: ${AUTH_ENABLED:-false}"
echo "   Redis: ${REDIS_ENABLED:-false}"
echo "   Claude API: ${CLAUDE_API_KEY:0:10}..."
echo "   Namespace: ${NAMESPACE:-ai-chatbot}"

echo ""
echo "✅ Environment validation completed successfully!"
echo "🚀 You can now run: ./scripts/deploy.sh $ENVIRONMENT"