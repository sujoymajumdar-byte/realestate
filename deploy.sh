#!/bin/bash
set -e

REGION="us-east-2"
ACCOUNT="737206604062"
REPO="realestate/website"
IMAGE="$ACCOUNT.dkr.ecr.$REGION.amazonaws.com/$REPO"

echo "Setting up buildx for cross-platform build..."
docker buildx inspect multiarch 2>/dev/null || docker buildx create --name multiarch --driver docker-container
docker buildx use multiarch
docker buildx inspect --bootstrap

echo "Building image for linux/amd64..."
docker buildx build --platform linux/amd64 --load -t realestate:latest .

echo "Logging in to ECR..."
aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$ACCOUNT.dkr.ecr.$REGION.amazonaws.com"

echo "Tagging..."
docker tag realestate:latest "$IMAGE:latest"

echo "Pushing..."
docker push "$IMAGE:latest"

echo "Forcing ECS redeploy..."
aws ecs update-service --cluster default --service website-5375 --force-new-deployment --region "$REGION"

echo "Done. ECS is rolling out the new image (canary deployment, ~3+ min)."
echo "url:  https://we-e09698bd616040ea9cae593890364db0.ecs.us-east-2.on.aws"
