#!/bin/bash

# Deploy FDE Action Board using Bicep template

set -e

RESOURCE_GROUP="${RESOURCE_GROUP:-fde-action-board-rg}"
LOCATION="${LOCATION:-eastus}"
DEPLOYMENT_NAME="fde-action-board-deployment-$(date +%Y%m%d-%H%M%S)"

echo "Deploying FDE Action Board to Azure..."
echo "Resource Group: $RESOURCE_GROUP"
echo "Location: $LOCATION"
echo ""

# Prompt for OpenAI API Key
echo "Please enter your OpenAI API Key:"
read -s OPENAI_API_KEY
echo ""

# Create resource group
echo "Creating resource group..."
az group create \
    --name "$RESOURCE_GROUP" \
    --location "$LOCATION"

# Deploy Bicep template
echo ""
echo "Deploying infrastructure..."
az deployment group create \
    --name "$DEPLOYMENT_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --template-file main.bicep \
    --parameters openAiApiKey="$OPENAI_API_KEY" \
    --query 'properties.outputs' \
    --output table

echo ""
echo "Deployment complete!"
echo ""
echo "To get the app URL:"
echo "  az deployment group show --name $DEPLOYMENT_NAME --resource-group $RESOURCE_GROUP --query properties.outputs.appServiceUrl.value -o tsv"
echo ""
