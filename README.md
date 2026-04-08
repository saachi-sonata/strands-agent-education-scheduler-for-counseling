# Education Scheduler for Counseling

An AI agent built with [Strands Agents](https://github.com/strands-agents/sdk-python) that manages student enrollment, personalizes assessments, applies decision gates, and orchestrates via SIS to improve retention. Deployed to [Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock/latest/userguide/agentcore.html).

## Project Structure

```
.
├── main.py                 # Local interactive CLI
├── app.py                  # AgentCore HTTP entrypoint (port 8080)
├── agents/
│   └── education_scheduler_for_counseling.py   # Agent definition + model config
├── tools/
│   ├── course_intake.py        # Collect/validate enrollment data
│   ├── retrieve.py             # RAG retrieve phase
│   ├── ground.py               # RAG ground phase
│   ├── proctoring.py           # Monitor + decision gates
│   ├── personalized_plan.py    # Custom learning schedules
│   ├── progress_review.py      # Track student progress
│   ├── intervention.py         # At-risk student interventions
│   └── transcript_update.py    # Final payload assembly + LMS storage
├── requirements.txt        # Python dependencies
├── pyproject.toml          # Package configuration
└── .env                    # Environment variables (local use)
```

## Prerequisites

- **Python 3.10+**
- **AgentCore CLI** (for cloud deployment): `pip install bedrock-agentcore-starter-toolkit`

### Choose Your Model Provider

This agent supports multiple model providers. You only need credentials for the one you choose.

#### Option A: AWS Bedrock (default)

Requires an AWS account with Bedrock model access enabled.

1. **Install the AWS CLI v2**: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html

2. **Configure credentials**:
   ```bash
   aws configure
   ```
   Enter your AWS Access Key ID, Secret Access Key, and region (`us-east-1`). This stores credentials in `~/.aws/credentials`.

3. **IAM permissions** — your IAM user/role needs at minimum:
   - `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` — to call models
   - `bedrock:ListFoundationModels` and `bedrock:ListInferenceProfiles` — to list models
   - If deploying to AgentCore, you also need: `ecr:*`, `iam:CreateRole`, `iam:AttachRolePolicy`, `codebuild:*`, `s3:*`, and `bedrock-agentcore:*`
   - Users with `AdministratorAccess` already have all of the above.

4. **Enable model access** — this is separate from IAM permissions. Even with admin access, models must be explicitly enabled at the account level:
   - Go to the [Bedrock console](https://console.aws.amazon.com/bedrock/home#/modelaccess)
   - Navigate to **"Model access"** in the left sidebar
   - Click **"Modify model access"**
   - Check **Anthropic > Claude** models and submit
   - Wait for access status to show "Access granted" (usually instant)
   
   Without this step, you will get `AccessDeniedException` even with full IAM permissions.

5. **Verify setup**:
   ```bash
   # Check credentials work
   aws sts get-caller-identity

   # Check you can see Claude models
   aws bedrock list-inference-profiles --query "inferenceProfileSummaries[?contains(inferenceProfileId, 'claude')].[inferenceProfileId]" --output table --region us-east-1
   ```
   
   If the table is empty, model access hasn't been enabled (step 4). If the command fails with a permissions error, check your IAM permissions (step 3).

#### Option B: OpenAI

No AWS account needed.

1. Get an API key from https://platform.openai.com/api-keys
2. Set in `.env`:
   ```env
   STRANDS_MODEL_PROVIDER=openai
   OPENAI_API_KEY=sk-...
   ```
3. Install the extra dependency:
   ```bash
   pip install -e ".[openai]"
   ```

#### Option C: Anthropic (direct API)

No AWS account needed.

1. Get an API key from https://console.anthropic.com/settings/keys
2. Set in `.env`:
   ```env
   STRANDS_MODEL_PROVIDER=anthropic
   ANTHROPIC_API_KEY=sk-ant-...
   ```
3. Install the extra dependency:
   ```bash
   pip install -e ".[anthropic]"
   ```

#### Option D: Ollama (fully local, no API keys)

Runs models on your own machine. No account or API key needed.

1. Install Ollama: https://ollama.com/download
2. Pull a model and start serving:
   ```bash
   ollama pull llama3
   ollama serve
   ```
3. Set in `.env`:
   ```env
   STRANDS_MODEL_PROVIDER=ollama
   OLLAMA_HOST=http://localhost:11434
   ```
4. Install the extra dependency:
   ```bash
   pip install -e ".[ollama]"
   ```

## Setup

### 1. Unzip and Install Dependencies

```bash
unzip strands-agent-education_scheduler_for_counseling.zip
cd strands-agent-education_scheduler_for_counseling

pip install -r requirements.txt
```

### 2. Configure Environment

Edit the `.env` file with your provider settings. At minimum for the default (Bedrock):

```env
AWS_REGION=us-east-1
AWS_PROFILE=default
```

For other providers, see the provider options above and set the corresponding environment variables in `.env`.

### 3. Test Locally

```bash
python main.py
```

This starts an interactive chat session with the agent. Type `quit` to exit.

If this works, your credentials and model access are correctly configured.

## Deploy to Amazon Bedrock AgentCore

> **Note**: Cloud deployment requires AWS credentials (Option A above). If you're using OpenAI, Anthropic, or Ollama, you can still run the agent locally — just skip this section.

### Required IAM Permissions

`agentcore deploy` creates several AWS resources on your behalf. Your IAM user/role needs permissions for:

| Service | Actions | Purpose |
|---------|---------|---------|
| IAM | `CreateRole`, `PutRolePolicy`, `AttachRolePolicy`, `GetRole`, `PassRole` | Creates execution role + CodeBuild role |
| ECR | `CreateRepository`, `GetAuthorizationToken`, `BatchGetImage`, `PutImage` | Creates repo and pushes container image |
| CodeBuild | `CreateProject`, `StartBuild`, `BatchGetBuilds` | Builds ARM64 container in the cloud |
| S3 | `CreateBucket`, `PutObject`, `GetObject` | Uploads source code for CodeBuild |
| Bedrock AgentCore | `CreateAgentRuntime`, `GetAgentRuntime`, `InvokeAgentRuntime` | Creates and invokes the runtime |
| CloudWatch Logs | `CreateLogGroup`, `DescribeLogGroups`, `GetLogEvents` | Viewing runtime logs |
| STS | `GetCallerIdentity` | Detects account ID |

**Required managed policies**:
- `AmazonBedrockFullAccess`
- `AmazonEC2ContainerRegistryFullAccess`
- `AWSCodeBuildAdminAccess`
- `AmazonS3FullAccess`
- `IAMFullAccess`
- `CloudWatchLogsFullAccess`

### Step 1: Configure

```bash
agentcore configure -c -n edu_scheduler_agent -e app.py -dt container -r us-east-1 -p HTTP -ni
```

This creates a `.bedrock_agentcore.yaml` config file. The CLI auto-detects your AWS account ID and sets up ECR repository and IAM role creation.

### Step 2: Deploy

```bash
agentcore deploy
```

To deploy with a specific model:

```bash
agentcore deploy --env STRANDS_MODEL_ID=us.anthropic.claude-sonnet-4-6
```

If no `--env` is passed, the agent defaults to `us.anthropic.claude-sonnet-4-20250514-v1:0` (Claude Sonnet 4).

This command handles everything:
- Creates an ECR repository for the container image
- Creates IAM execution roles with Bedrock permissions
- Builds an ARM64 Docker image via AWS CodeBuild (no local Docker required)
- Pushes the image to ECR
- Creates the AgentCore runtime
- Creates a memory resource (short-term, 30-day retention)

First deploy takes 3-5 minutes. Subsequent deploys are faster.

### Step 3: Invoke

```bash
agentcore invoke
```

### Check Status

```bash
agentcore status
```

### View Logs

If invocation fails, check CloudWatch logs:

```bash
agentcore obs logs
```

### Tear Down

```bash
agentcore destroy -a edu_scheduler_agent
```

This removes the runtime, IAM roles, CodeBuild project, and S3 artifacts. The ECR repository may need manual cleanup:

```bash
aws ecr delete-repository --repository-name bedrock-agentcore-edu_scheduler_agent --force --region us-east-1
```

## How It Works

### Model Configuration

The agent uses Amazon Bedrock by default. The model is set in `agents/education_scheduler_for_counseling.py`:

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `STRANDS_MODEL_PROVIDER` | `bedrock` | Model provider (`bedrock`, `openai`, `anthropic`, `ollama`) |
| `STRANDS_MODEL_ID` | `us.anthropic.claude-sonnet-4-20250514-v1:0` | Bedrock inference profile ID |

To change the model at deploy time:

| Model | Deploy command |
|-------|---------------|
| Claude Sonnet 4 (default) | `agentcore deploy` |
| Claude Sonnet 4.6 | `agentcore deploy --env STRANDS_MODEL_ID=us.anthropic.claude-sonnet-4-6` |
| Claude Sonnet 4.5 | `agentcore deploy --env STRANDS_MODEL_ID=us.anthropic.claude-sonnet-4-5-20250929-v1:0` |
| Claude 3.7 Sonnet | `agentcore deploy --env STRANDS_MODEL_ID=us.anthropic.claude-3-7-sonnet-20250219-v1:0` |

To change the model later, redeploy with a different `--env` value.

### Authentication

- **Locally**: Uses your `~/.aws/credentials` file (the profile set in `.env`)
- **In the cloud**: The AgentCore runtime assumes an auto-created IAM execution role with Bedrock permissions. No access keys needed in the container.

### Architecture

```
User
  └─> agentcore invoke
        └─> AgentCore Runtime (container on AWS)
              └─> app.py (HTTP server, port 8080)
                    └─> education_scheduler_for_counseling agent
                          └─> Bedrock ConverseStream API
                                └─> Claude Sonnet 4 (inference profile)
```

## Changing the Model

To use a different model, edit the default in `agents/education_scheduler_for_counseling.py` line 41, or set the `STRANDS_MODEL_ID` environment variable.

Available Bedrock inference profiles (run `aws bedrock list-inference-profiles` to get the current list):

| Model | Inference Profile ID |
|-------|---------------------|
| Claude Sonnet 4 | `us.anthropic.claude-sonnet-4-20250514-v1:0` |
| Claude Sonnet 4.5 | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` |
| Claude Sonnet 4.6 | `us.anthropic.claude-sonnet-4-6` |
| Claude 3.7 Sonnet | `us.anthropic.claude-3-7-sonnet-20250219-v1:0` |

**Important**: Use the inference profile ID (with the `us.` or `global.` prefix), not the base model ID. On-demand Bedrock models require inference profiles.

## Customization

- **Tools**: Edit files in `tools/` to add your business logic
- **System prompt**: Modify `SYSTEM_PROMPT` in `agents/education_scheduler_for_counseling.py`
- **Model provider**: Set `STRANDS_MODEL_PROVIDER` env var or pass a model to `create_education_scheduler_for_counseling_agent(model=...)`

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `The provided model identifier is invalid` | Wrong model ID format | Use an inference profile ID (e.g., `us.anthropic.claude-sonnet-4-20250514-v1:0`) not a base model ID |
| `Invocation of model ID ... with on-demand throughput isn't supported` | Using base model ID instead of inference profile | Switch to the `us.` prefixed inference profile ID |
| `Unable to locate credentials` | AWS credentials not configured | Run `aws configure` and enter your access key, secret key, and region |
| `AccessDeniedException` when calling Bedrock | Model access not enabled | Go to Bedrock console > Model access and request access to the model |
| `Configuration not found: .bedrock_agentcore.yaml` | Running `agentcore deploy` from wrong directory or config was deleted | `cd` into the project directory and run `agentcore configure` first |
| `RuntimeClientError ... 500 from runtime` | Container crash at invocation | Check CloudWatch logs with `agentcore obs logs` |
| `Could not connect to the endpoint URL` | Network/proxy issue | Check VPN, proxy settings, and that your AWS CLI can reach AWS endpoints |
| `Unknown STRANDS_MODEL_PROVIDER: ...` | Typo in `.env` provider name | Must be one of: `bedrock`, `openai`, `anthropic`, `ollama` |
| `AuthenticationError` (OpenAI/Anthropic) | Invalid or missing API key | Check your API key in `.env` is correct and has not expired |

## License

Generated code is yours to use under any license you choose.
Strands Agents SDK is licensed under Apache 2.0.
