SHELL := /bin/bash
.DEFAULT_GOAL := help

BUF              ?= $(shell command -v buf 2>/dev/null || echo "go run github.com/bufbuild/buf/cmd/buf@latest")
BREAKING_AGAINST ?= .git#branch=main
COMPOSE_FILE     ?= deploy/compose.yaml

.PHONY: help lint format format-check breaking generate clean compose-check check server-up server-down server-status

help: ## Show available targets
	@awk 'BEGIN {FS = ":.*## "; printf "\nUsage: make \033[36m<target>\033[0m\n\n"} \
	  /^[a-zA-Z0-9_-]+:.*## / {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo ""

lint: ## Lint proto files with Buf
	$(BUF) lint

format: ## Format proto files in place
	$(BUF) format -w

format-check: ## Verify proto formatting without modifying files
	$(BUF) format --diff --exit-code

breaking: ## Check for breaking proto changes against $(BREAKING_AGAINST)
	$(BUF) breaking --against '$(BREAKING_AGAINST)'

generate: ## Generate Go, Java, Python, and TypeScript stubs into gen/
	$(BUF) generate

compose-check: ## Validate Docker Compose configuration
	docker compose -f $(COMPOSE_FILE) --profile infra config --quiet
	docker compose -f $(COMPOSE_FILE) --profile full config --quiet

clean: ## Remove generated stubs
	rm -rf gen

check: format-check lint generate compose-check ## Run format-check, lint, generate, and compose-check

server-up: ## Start on-demand demo EC2 instance
	./deploy/scripts/ec2-control.sh up

server-down: ## Stop on-demand demo EC2 instance
	./deploy/scripts/ec2-control.sh down

server-status: ## Show on-demand demo EC2 instance state and public IP
	./deploy/scripts/ec2-control.sh status
