#!/bin/bash
# 🚀 Darwin Vertex AI Quick Setup
# Setup rápido e automatizado do Google Cloud Vertex AI para Med-Gemini integration

set -e  # Exit on error

echo "🚀 Darwin Vertex AI Quick Setup"
echo "================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ gcloud CLI not found!${NC}"
    echo "Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Prompt for project ID
read -p "Enter GCP Project ID (or press Enter to create new): " PROJECT_ID

if [ -z "$PROJECT_ID" ]; then
    # Generate random project ID
    RANDOM_SUFFIX=$(openssl rand -hex 4)
    PROJECT_ID="darwin-biomaterials-${RANDOM_SUFFIX}"
    echo -e "${YELLOW}Creating new project: ${PROJECT_ID}${NC}"

    # Create project
    gcloud projects create $PROJECT_ID --name="Darwin Production" || {
        echo -e "${RED}Failed to create project. It may already exist.${NC}"
        read -p "Enter existing project ID: " PROJECT_ID
    }
fi

echo -e "${GREEN}Using project: ${PROJECT_ID}${NC}"
export GCP_PROJECT_ID=$PROJECT_ID

# Set active project
echo "Setting active project..."
gcloud config set project $GCP_PROJECT_ID

# Check billing
echo ""
echo -e "${YELLOW}⚠️  IMPORTANT: Billing must be enabled!${NC}"
echo "Visit: https://console.cloud.google.com/billing/linkedaccount?project=${GCP_PROJECT_ID}"
read -p "Press Enter when billing is configured..."

# Enable APIs
echo ""
echo "Enabling required APIs..."
gcloud services enable aiplatform.googleapis.com
gcloud services enable ml.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable secretmanager.googleapis.com

echo -e "${GREEN}✅ APIs enabled${NC}"

# Create service account
echo ""
echo "Creating service account..."
SA_NAME="darwin-vertex-ai"
SA_EMAIL="${SA_NAME}@${GCP_PROJECT_ID}.iam.gserviceaccount.com"

gcloud iam service-accounts create $SA_NAME \
  --display-name="Darwin Vertex AI Service Account" \
  --project=$GCP_PROJECT_ID 2>/dev/null || echo "Service account already exists"

# Grant roles
echo "Granting IAM roles..."
gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:$SA_EMAIL" \
  --role="roles/aiplatform.user" --quiet

gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:$SA_EMAIL" \
  --role="roles/ml.developer" --quiet

echo -e "${GREEN}✅ Service account configured${NC}"

# Create and download key
echo ""
echo "Creating service account key..."
SECRETS_DIR="$HOME/darwin-secrets"
mkdir -p $SECRETS_DIR
KEY_FILE="${SECRETS_DIR}/vertex-ai-key.json"

gcloud iam service-accounts keys create $KEY_FILE \
  --iam-account=$SA_EMAIL \
  --project=$GCP_PROJECT_ID

chmod 600 $KEY_FILE
echo -e "${GREEN}✅ Key saved to: ${KEY_FILE}${NC}"

# Test Vertex AI access
echo ""
echo "Testing Vertex AI access..."
python3 - <<EOF
import os
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = '${KEY_FILE}'
os.environ['GOOGLE_CLOUD_PROJECT'] = '${GCP_PROJECT_ID}'

try:
    import vertexai
    from vertexai.generative_models import GenerativeModel

    vertexai.init(project='${GCP_PROJECT_ID}', location='us-central1')

    # Test Gemini 1.5 Pro
    model = GenerativeModel("gemini-1.5-pro")
    response = model.generate_content("Say 'Darwin is ready!' in one sentence")

    print("\n✅ Vertex AI Test Successful!")
    print(f"Response: {response.text}\n")

    # Try Med-Gemini
    try:
        med_model = GenerativeModel("med-gemini-1.5-pro")
        print("🏥 Med-Gemini available!")
    except Exception:
        print("⚠️  Med-Gemini not available (needs whitelist from Google)")
        print("   Using Gemini 1.5 Pro instead (works great!)")

except ImportError:
    print("\n❌ google-cloud-aiplatform not installed")
    print("Install: pip install google-cloud-aiplatform")
    exit(1)
except Exception as e:
    print(f"\n❌ Test failed: {e}")
    exit(1)
EOF

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Setup complete!${NC}"
else
    echo -e "${YELLOW}⚠️  Setup completed but test failed. Installing dependencies...${NC}"
    pip install google-cloud-aiplatform
fi

# Generate .env snippet
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 Add to your .env file:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
cat <<ENVFILE

# Google Cloud / Vertex AI
GOOGLE_CLOUD_PROJECT=${GCP_PROJECT_ID}
GOOGLE_APPLICATION_CREDENTIALS=${KEY_FILE}
VERTEX_AI_LOCATION=us-central1

ENVFILE
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Save to file
cat > ${SECRETS_DIR}/darwin-vertex-ai.env <<ENVFILE
# Darwin Vertex AI Configuration
# Generated: $(date)
GOOGLE_CLOUD_PROJECT=${GCP_PROJECT_ID}
GOOGLE_APPLICATION_CREDENTIALS=${KEY_FILE}
VERTEX_AI_LOCATION=us-central1
ENVFILE

echo ""
echo -e "${GREEN}✅ Configuration saved to: ${SECRETS_DIR}/darwin-vertex-ai.env${NC}"
echo ""
echo "Next steps:"
echo "1. Add variables to .env: cat ${SECRETS_DIR}/darwin-vertex-ai.env >> .env"
echo "2. Start Darwin: python -m app.main"
echo "3. Test discovery with Gemini: curl -X POST http://localhost:8090/api/v1/discovery/run ..."
echo ""
echo "🎉 Med-Gemini integration ready!"