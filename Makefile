SHELL := /bin/bash

PROJECT ?= newust
REGION ?= us-central1
REPO ?= newust

.PHONY: build push deploy

build:
	@echo "Building images..."
	docker build -t $(PROJECT)/operate-i-api ./backend/operate-i
	docker build -t $(PROJECT)/originate-api ./backend/originate
	docker build -t $(PROJECT)/profile-manager-api ./backend/profile-manager
	docker build -t $(PROJECT)/operate-external-api ./backend/operate-external
	docker build -t $(PROJECT)/admin-api ./backend/admin
	docker build -t $(PROJECT)/integration-api ./backend/integration

push:
	@echo "Tagging and pushing to Artifact Registry..."
	gcloud auth configure-docker $(REGION)-docker.pkg.dev -q
	docker tag $(PROJECT)/operate-i-api $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/operate-i-api:latest
	docker tag $(PROJECT)/originate-api $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/originate-api:latest
	docker tag $(PROJECT)/profile-manager-api $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/profile-manager-api:latest
	docker tag $(PROJECT)/operate-external-api $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/operate-external-api:latest
	docker tag $(PROJECT)/admin-api $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/admin-api:latest
	docker tag $(PROJECT)/integration-api $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/integration-api:latest
	docker push $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/operate-i-api:latest
	docker push $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/originate-api:latest
	docker push $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/profile-manager-api:latest
	docker push $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/operate-external-api:latest
	docker push $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/admin-api:latest
	docker push $(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO)/integration-api:latest

deploy:
	@echo "Deploying to Cloud Run..."
	gcloud run services replace infrastructure/cloudrun/service-operate-i.yaml --region $(REGION) --project $$GCP_PROJECT_ID
	gcloud run services replace infrastructure/cloudrun/service-originate.yaml --region $(REGION) --project $$GCP_PROJECT_ID
	gcloud run services replace infrastructure/cloudrun/service-profile-manager.yaml --region $(REGION) --project $$GCP_PROJECT_ID
	gcloud run services replace infrastructure/cloudrun/service-operate-external.yaml --region $(REGION) --project $$GCP_PROJECT_ID
	gcloud run services replace infrastructure/cloudrun/service-admin.yaml --region $(REGION) --project $$GCP_PROJECT_ID
	gcloud run services replace infrastructure/cloudrun/service-integration.yaml --region $(REGION) --project $$GCP_PROJECT_ID


