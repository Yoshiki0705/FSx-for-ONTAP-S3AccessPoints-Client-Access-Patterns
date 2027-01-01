# Microsoft Copilot Studio: use as an MCP client
🌐 **Language**: [日本語](README.md) | **English**
<!-- spoke-checked: copilot -->
> **Confirmation level**: Status: not tried (reason: time; preparing a Copilot Studio tenant and connecting it to an MCP server remain to be done). This repository has no record of Copilot Studio calling an MCP server that reads FSx for ONTAP S3 Access Points. The connection methods, authentication methods, transport and licensing of Copilot Studio, and the authentication options on the AWS side, are what the official documentation says (`D`, 2027-01-01). `D` means the official documentation says so, and `C` means neither a measurement nor the documentation confirms it ([legend](../../../docs/compatibility-matrix.en.md)). **Check first**: the implementation of an MCP setup that uses an FSx for ONTAP access point is in [Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns). This page holds only the steps and decision items for the calling side, Copilot Studio calling that MCP gateway. A Copilot Studio trial cannot publish an agent, so confirmation stops at the test chat panel.
## Overview and target use cases
This is for organizations that use both Microsoft 365 and AWS and want a Copilot Studio agent to answer questions from documents kept on NFS or SMB. Copilot Studio can call the tools and resources that a connected MCP server publishes as agent tools (prompts are not supported; [official documentation](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agent-extend-action-mcp)). The documents stay on the FSx for ONTAP volume, and an MCP server on the AWS side (an Amazon Bedrock AgentCore gateway and the AWS Lambda function behind it) reads them through S3 Access Points. In this repository, Copilot Studio is the MCP client.
| Use case | What happens | Confirmation on this page |
|---|---|---|
| Questions on policies and product guides | The agent answers from documents placed on a department share, with citations | Not tried (reason: time) |
| Listing and reading documents | The agent calls the access point key listing and object retrieval as tools (close to N3 in [use cases](../../../docs/use-cases.en.md)) | Not tried (reason: time) |
| Narrowing by user | The documents returned change according to the group of the user who calls | Not tried (reason: time) |
## Comparison of the routes from Copilot to FSx for ONTAP data
Microsoft offers four entry points. As in [how to choose](../../../docs/how-to-choose.en.md), the table lists each route's constraints under the same items, including the route this page covers. This repository has not run any of the routes against FSx for ONTAP.
| Item | Copilot Studio MCP tool (this page) | Microsoft 365 Copilot federated connectors (MCP-based; the custom form built by your organization) | Microsoft 365 Copilot File Share connector | OneLake shortcut and Foundry IQ |
|---|---|---|---|---|
| Entry on the FSx for ONTAP side | S3 Access Points (read by an MCP server on the AWS side) | The same MCP server. S3 Access Points | An SMB share (as a Windows file share) | S3 Access Points (S3-compatible shortcut) |
| Microsoft-side users | Agents built in Copilot Studio | Microsoft 365 Copilot Chat, agents, Researcher and others | Microsoft Search and Microsoft 365 Copilot | Foundry agents |
| Where the data lives | Stays on FSx for ONTAP. Depends on the MCP server implementation (whether an index exists depends on the design) | External data is not indexed into Microsoft 365 | Indexed into Microsoft 365 | A reference is created on the Fabric side, and Foundry IQ holds an index |
| Unit of authorization | The MCP server that receives the OAuth 2.0 token decides | Called with the user's permissions. Microsoft Entra SSO or OAuth 2.0 | Share ACLs or NTFS ACLs. The users and groups in the ACLs must be managed by AD | Shortcut-derived content is excluded from permission-aware retrieval results (preview) |
| Reflecting updates | Immediate if the MCP server reads each time. At the sync if an index sits between | No index refresh to wait for, because it reads each time | Full crawl only. No incremental crawl | At the indexer run. No fixed time for permission changes to take effect |
| Microsoft-side licensing | Copilot Studio (trial or standalone subscription) | A Microsoft 365 Copilot add-on per user (or Microsoft 365 E7) | A Microsoft 365 license covers the search index. Grounding Copilot answers needs the Microsoft 365 Copilot add-on | Fabric, Azure AI Search and Foundry subscriptions |
| Main constraints | "Known constraints" below | If the MCP server restricts source IPs, allow the static egress IPs of Microsoft 365 Copilot. An administrator approval and a rollout scope setting for users are needed | Files over 100 MB are not indexed. Up to 20 shares per connection. The agent runs on a Windows host | S3-compatible shortcuts accept only an access key and secret |
| Confirmation level | `D` (connection method); behavior is `C` | `D` (mechanism); behavior is `C` | `D`; behavior is `C` | `D`; behavior is `C` |
The sources are in the table at the end. Whether one MCP server can be called from both a Copilot Studio tool and a Microsoft 365 Copilot federated connector is stated in neither document (`C`). Both documents assume an MCP server URL and OAuth 2.0, so the same gateway might be reusable.
## Prerequisites
For the prerequisites and limits of S3 Access Points, see the [S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) in the Playbook (FSx-for-ONTAP-Adoption-Playbook, the parent index of this repository, which holds the S3 Access Points specifications and limits). The note is in Japanese.
The implementation of the AWS-side setup (an AgentCore gateway and a Lambda function that reads the access point) is in the [AgentCore MCP gateway tool definitions](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns/blob/v10.0.0-portal-line-icons-and-deps/docs/agentcore-mcp-tools.md) of Serverless-Patterns (FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns, a separate repository with the implementations for follow-on serverless processing). That document uses a different MCP client (Amazon Quick Suite) as the caller, so the authentication settings need to be adapted for Copilot Studio.
The official documentation states these prerequisites for Copilot Studio (`D`, 2027-01-01).
- To use MCP, turn on generative orchestration.
- A trial can reject a personal email address. Use a work or school account. A trial lets you create agents and try them in the test chat panel, but you cannot publish them.
- The Microsoft Teams plan (included in some Microsoft 365 subscriptions) cannot use generative orchestration or Power Platform premium connectors. To use MCP, choose a standalone Copilot Studio subscription.
- A connection to an MCP server goes through a Power Platform connector, so a data policy that applies to connectors also applies to the MCP server and its tools.
Approval by a Microsoft-side administrator may be needed. If an organization policy limits an MCP tool to specific users or groups, approval in the Microsoft 365 admin center is needed.
## Architecture and flow
The flow has six stages. The part from Copilot Studio to the MCP endpoint is what the official documentation says (`D`). The Lambda function behind the endpoint reading FSx for ONTAP, driven from Copilot Studio, has no source or record yet (`C`).
1. A user asks the Copilot Studio agent a question. With generative orchestration, the agent decides whether to call the MCP server's tools from the server description.
2. On first use, Copilot Studio asks the user to sign in through the OAuth 2.0 authorization code flow. The authorization server is an IdP (a service that manages identities) such as Amazon Cognito or Microsoft Entra ID.
3. Copilot Studio calls the gateway's `/mcp` endpoint with Streamable MCP. The SSE form has not been supported since August 2025.
4. The AgentCore gateway validates the JWT (the OAuth access token). If the token is missing or invalid, it returns `401` and a `WWW-Authenticate` header that points to the authorization server.
5. The gateway passes the tool call to AWS Lambda. To narrow by user, a REQUEST interceptor on the gateway (a Lambda pre-processor) reads the user's group from the token and replaces the tool arguments.
6. The Lambda function reads the documents through the access point alias with the S3 API and returns the result.
AgentCore gateway inbound authorization has three kinds: JWT, IAM, and forms that delegate authorization to another component. Copilot Studio MCP authentication has three kinds: none, API key and OAuth 2.0, and it has no SigV4 signing. The forms both sides share are therefore JWT and OAuth 2.0. The AWS documentation says not to use the delegated form `NONE` in production unless authorization and throttling are implemented outside the gateway.
The IdP choices compare as follows.
| Item | Amazon Cognito | Microsoft Entra ID |
|---|---|---|
| Advantage | The Serverless-Patterns setup uses Cognito. A third-party procedure exists (note below) | Copilot Studio users sign in with accounts they already have |
| Constraint | A user pool separate from the Copilot Studio users is needed | A third-party source says it does not support dynamic client registration, so configure Manual (`C`) |
| Combination with the AgentCore gateway | Can be used for JWT validation (`D`) | An AWS blog names it as an example IdP. A connection from Copilot Studio has no source or record yet (`C`) |
A third-party procedure (Cognito, OAuth 2.0 Manual, MCP protocol version 2025-03-26 specified) is published ([the article](https://www.mr70.eu/posts/copilot-studio-aws-agentcore-gateway-cognito/)). It is not official documentation, and this repository has not reproduced it.
## Setup steps
Only steps confirmed in the official documentation are written. Copilot Studio screen names stay as in the English documentation (`D`, 2027-01-01).
AWS side
1. Prepare a volume with an access point attached, and a Lambda function that reads the access point. The implementation is in Serverless-Patterns.
2. Register an OAuth 2.0 authorization code flow app (a client) with the IdP. Issue a client secret, and register the redirect URI that Copilot Studio shows later.
3. Create the AgentCore gateway with `CUSTOM_JWT`. Set the IdP `discoveryUrl`, the allowed clients (`allowedClients`), and, if needed, the allowed scopes (`allowedScopes`) ([AWS documentation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-inbound-auth.html)).
4. Note the gateway MCP endpoint (`https://<gateway-id>.gateway.bedrock-agentcore.<region>.amazonaws.com/mcp`).
Copilot Studio side
5. In the target agent, open Tools, Add a tool, New tool, and Model Context Protocol. The MCP onboarding wizard opens.
6. Enter Server name, Server description and Server URL. The description is what the agent uses to decide whether to call this server, so state briefly which documents it can read.
7. Select OAuth 2.0 for authentication. The types are Dynamic discovery, Dynamic and Manual. Whether Dynamic discovery works depends on whether the IdP supports dynamic client registration, and this repository holds no record of it (`C`). For Manual, enter Client ID, Client secret, Authorization URL, Token URL template, Refresh URL and Scopes.
8. When you select Create, a callback URL appears. Add this URL to the allowed redirect URIs of the IdP client registered in step 2.
9. Go through Next and Create a new connection, and sign in. Select Add to agent.
10. If some tools are not needed, turn off Allow all on the agent's tool page and turn on only the ones you need. Publish is needed to apply the change.
## Verification steps
Not tried (reason: time). Check in this order, and record each result with the date and version in a measurement record.
1. A control that should succeed: connect the MCP server that the official documentation names as a reference implementation ([search-species-resources-typescript in CopilotStudioSamples](https://github.com/microsoft/CopilotStudioSamples/tree/main/extensibility/mcp/search-species-resources-typescript)) to the agent by the same method as steps 5 to 10, and confirm its tool can be called. If this fails, the cause is the Copilot Studio tenant or the procedure, not FSx for ONTAP.
2. Check the gateway alone: POST to `/mcp` without authentication and confirm that `401` and a `WWW-Authenticate` header come back (the [AWS blog](https://aws.amazon.com/blogs/machine-learning/building-a-secure-auth-code-flow-setup-using-agentcore-gateway-with-mcp-clients/) lists the same check). Confirm that `tools/list` with a token succeeds.
3. In the Copilot Studio test chat panel, ask about a document everyone can read and confirm that the access point document comes back as the source.
4. Narrowing by user: with two users in different groups, ask about a document for one group only and confirm that the returned documents differ.
5. Reflection check: rewrite or delete the source document and measure the time until the answer changes. Write in the result whether the MCP server reads each time or an index sits between.
6. Large results: record how a long result is truncated and how the error appears (listed as a known issue in the official documentation).
## Known constraints
These are the Copilot Studio constraints the official documentation states (`D`, 2027-01-01).
- The transport is Streamable only.
- MCP prompts cannot be used, only tools and resources. A resource can be used only when it is set as the output of an MCP server tool.
- In a tool input schema, a type field that is an array of multiple types is truncated. Tools with reference-type inputs are dropped from the list. Enum inputs are treated as strings.
- A large tool result is truncated or causes a token-limit error. Reduce what the MCP server returns.
- A tool that is added, removed or renamed can take 12 to 24 hours to appear in the agent's list, even after the connector is republished. No manual refresh exists.
- Changes the connected MCP server makes to its tools are reflected in the agent automatically. Connect only to servers run by an operator you trust.
Items with no source or record yet.
- Whether Copilot Studio can reach the public endpoint of the AgentCore gateway, and the range of Copilot Studio source IPs if you restrict by source IP (`C`).
- Whether Copilot Studio can connect through Dynamic discovery by using the authorization server pointer the gateway returns (`.well-known/oauth-protected-resource`) (`C`).
- Whether a Microsoft Entra ID token can be used for the gateway's JWT validation and for narrowing on the Lambda side. The name of the claim that carries the group differs by IdP (`C`).
- Measurements in other repositories record that AgentCore Runtime read an access point, and that the S3 connector of an Amazon Bedrock Managed Knowledge Base could not read an access point alias ([Playbook note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/agent-access-routes-after-reinvent-2026.md), 2026-12-04, `us-east-1`; in Japanese). This repository has not rerun them.
A search of the Playbook and the Spokes (17 repositories, `origin/main`) on 2027-01-01 found no record of a measurement in which Copilot read FSx for ONTAP data. The related entry is one row of the Playbook decision table ([data paths of AI agent services](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/decision-trees/ai-agent-service-data-access.md); the detail page is not written yet; in Japanese). The Serverless-Patterns hits are a feature-request document that lists Copilot in a comparison table, and an MCP server list that names GitHub Copilot, and neither covers Copilot Studio reading FSx for ONTAP data. The search result is listed in [results from other repositories](../../../docs/other-results.en.md), and the Playbook [evidence locator](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) points to where other topics are recorded.
The S3 Access Points constraints are in the Playbook. The official AWS tutorial sets the network origin of an access point read by Amazon Bedrock Knowledge Bases to Internet and the per-document limit to 50 MB ([tutorial](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/tutorial-build-rag-with-bedrock.html), `D`, 2027-01-01). These are prerequisites when you use Knowledge Bases behind the MCP server.
## How to choose
| Item | Content |
|---|---|
| Suited to | Giving Microsoft 365 users a dedicated agent built in Copilot Studio whose answers are grounded in FSx for ONTAP documents. Organizations that can place an MCP server on the AWS side. Not tried (reason: time) |
| Constraints | See "Known constraints" and the route comparison table. Not tried (reason: time) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |
## Cleanup and rollback
- Copilot Studio: remove the MCP server tool on the agent's tool page and Publish. Delete the connection and the connector you created.
- IdP: disable the app (client), delete it, and revoke the tokens it issued.
- AgentCore: delete the gateway, the interceptor and the Lambda function.
- Trial: after it expires, agents keep working for up to 90 days according to the documentation. Delete the agent if it is not needed.
## Confirmation levels and sources
| Item | Level | Source |
|---|---|---|
| Copilot Studio MCP connection methods and authentication types | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/mcp-add-existing-server-to-agent (2027-01-01) |
| MCP tools and resources support, generative orchestration requirement | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/agent-extend-action-mcp (2027-01-01) |
| Narrowing tools and publishing | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/mcp-add-components-to-agent (2027-01-01) |
| Known MCP issues | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/mcp-troubleshooting (2027-01-01) |
| Trial and licensing | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions (2027-01-01) |
| AgentCore gateway authentication types | `D` | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-inbound-auth.html (2027-01-01) |
| Gateway interceptors | `D` | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-interceptors.html (2027-01-01) |
| Amazon Bedrock Knowledge Bases and access point conditions | `D` | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/tutorial-build-rag-with-bedrock.html (2027-01-01) |
| Microsoft 365 Copilot federated connectors (MCP-based) | `D` | https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/federated-connectors-overview , https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/set-up-custom-federated-connectors (2027-01-01) |
| Licensing prerequisites of federated connectors | `D` | https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/prerequisites (2027-01-01) |
| File Share connector | `D` | https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/fileshare-connector (2027-01-01) |
| OneLake permissions and shortcuts | `D` | https://learn.microsoft.com/en-us/azure/search/search-indexer-onelake-permissions , https://learn.microsoft.com/en-us/fabric/onelake/create-s3-compatible-shortcut (2027-01-01) |
| Copilot Studio reading FSx for ONTAP documents | `C` | - |
| Narrowing by user with a Microsoft Entra ID token | `C` | - |
| Sharing one MCP server between federated connectors and Copilot Studio | `C` | - |
