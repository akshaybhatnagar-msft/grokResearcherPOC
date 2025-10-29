#!/bin/bash

# FDE Action Board - Azure App Service Deployment Script
# This script deploys the application to Azure App Service

set -e

# Configuration
RESOURCE_GROUP="${RESOURCE_GROUP:-fde-action-board-rg}"
LOCATION="${LOCATION:-eastus}"
APP_NAME="${APP_NAME:-fde-action-board-$(date +%s)}"
APP_SERVICE_PLAN="${APP_SERVICE_PLAN:-fde-action-board-plan}"
CONTAINER_REGISTRY="${CONTAINER_REGISTRY:-fdeactionboard}"
IMAGE_NAME="fde-action-board"
IMAGE_TAG="${IMAGE_TAG:-latest}"

echo "=========================================="
echo "FDE Action Board - Azure Deployment"
echo "=========================================="
echo ""
echo "Configuration:"
echo "  Resource Group: $RESOURCE_GROUP"
echo "  Location: $LOCATION"
echo "  App Name: $APP_NAME"
echo "  Container Registry: $CONTAINER_REGISTRY"
echo ""

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "Error: Azure CLI is not installed. Please install it first."
    echo "Visit: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
    exit 1
fi

# Check if logged in to Azure
echo "Checking Azure login status..."
if ! az account show &> /dev/null; then
    echo "Not logged in to Azure. Please log in..."
    az login
fi

# Create resource group
echo ""
echo "Creating resource group..."
az group create \
    --name "$RESOURCE_GROUP" \
    --location "$LOCATION" \
    --output table

# Create Azure Container Registry
echo ""
echo "Creating Azure Container Registry..."
az acr create \
    --resource-group "$RESOURCE_GROUP" \
    --name "$CONTAINER_REGISTRY" \
    --sku Basic \
    --admin-enabled true \
    --output table

# Get ACR credentials
echo ""
echo "Getting ACR credentials..."
ACR_USERNAME=$(az acr credential show --name "$CONTAINER_REGISTRY" --query username -o tsv)
ACR_PASSWORD=$(az acr credential show --name "$CONTAINER_REGISTRY" --query passwords[0].value -o tsv)
ACR_LOGIN_SERVER=$(az acr show --name "$CONTAINER_REGISTRY" --query loginServer -o tsv)

echo "ACR Login Server: $ACR_LOGIN_SERVER"

# Build and push Docker image
echo ""
echo "Building Docker image..."
cd "$(dirname "$0")/.."
docker build -t "$IMAGE_NAME:$IMAGE_TAG" .

echo ""
echo "Logging in to ACR..."
echo "$ACR_PASSWORD" | docker login "$ACR_LOGIN_SERVER" -u "$ACR_USERNAME" --password-stdin

echo ""
echo "Tagging and pushing image..."
docker tag "$IMAGE_NAME:$IMAGE_TAG" "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"
docker push "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG"

# Create App Service Plan
echo ""
echo "Creating App Service Plan..."
az appservice plan create \
    --name "$APP_SERVICE_PLAN" \
    --resource-group "$RESOURCE_GROUP" \
    --is-linux \
    --sku B1 \
    --output table

# Create Web App
echo ""
echo "Creating Web App..."
az webapp create \
    --resource-group "$RESOURCE_GROUP" \
    --plan "$APP_SERVICE_PLAN" \
    --name "$APP_NAME" \
    --deployment-container-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG" \
    --output table

# Configure container settings
echo ""
echo "Configuring container settings..."
az webapp config container set \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --docker-custom-image-name "$ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG" \
    --docker-registry-server-url "https://$ACR_LOGIN_SERVER" \
    --docker-registry-server-user "$ACR_USERNAME" \
    --docker-registry-server-password "$ACR_PASSWORD" \
    --output table

# Configure app settings
echo ""
echo "Configuring app settings..."
echo "Please enter your OpenAI API Key:"
read -s OPENAI_API_KEY

az webapp config appsettings set \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --settings \
        OPENAI_API_KEY="$OPENAI_API_KEY" \
        DATABASE_URL="sqlite:////home/data/fde_action_board.db" \
        WEBSITES_PORT=8000 \
        WEBSITES_CONTAINER_START_TIME_LIMIT=600 \
    --output table

# Enable container logging
echo ""
echo "Enabling container logging..."
az webapp log config \
    --name "$APP_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --docker-container-logging filesystem \
    --output table

# Get the app URL
APP_URL=$(az webapp show --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" --query defaultHostName -o tsv)

echo ""
echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "Your FDE Action Board is now deployed!"
echo ""
echo "App URL: https://$APP_URL"
echo "Resource Group: $RESOURCE_GROUP"
echo "App Name: $APP_NAME"
echo ""
echo "To view logs:"
echo "  az webapp log tail --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo ""
echo "To update the app:"
echo "  1. Build and push new image"
echo "  2. Restart the web app:"
echo "     az webapp restart --name $APP_NAME --resource-group $RESOURCE_GROUP"
echo ""
