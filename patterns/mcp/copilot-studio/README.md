# Microsoft Copilot Studio: MCP クライアントとしての利用
🌐 **言語**: **日本語** | [English](README.en.md)
<!-- spoke-checked: copilot -->
> **確認水準**: 状況は未測定です（理由: 時間。Copilot Studio のテナントの用意と、MCP サーバへの接続の作業が残っています）。FSx for ONTAP の S3 Access Points を読む MCP サーバを Copilot Studio から呼んだ記録は、このリポジトリにありません。Copilot Studio の接続方式、認証方式、トランスポート、ライセンスと、AWS 側の認証の選択肢は、公式ドキュメントで確認した内容です（`D`、2027-01-01）。`D` は公式文書に書かれていること、`C` は実測も文書もないことを指します（[凡例](../../../docs/compatibility-matrix.md)）。 **先に確かめること**: FSx for ONTAP のアクセスポイントを MCP から使う構成の実装は [Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns) にあり、このページはその MCP ゲートウェイを Copilot Studio から呼ぶ側の手順と判断項目だけを持ちます。Copilot Studio の試用版は、エージェントを公開できません。テスト用のチャット画面での確認までになります。
## 概要と対象の利用場面
Microsoft 365 と AWS の両方を使う組織で、NFS や SMB に置いた文書を、Copilot Studio のエージェントから質問に使う場面です。Copilot Studio は、接続した MCP サーバが公開するツールとリソースを、エージェントのツールとして呼べます（プロンプトは対象外です。[公式ドキュメント](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agent-extend-action-mcp)）。文書は FSx for ONTAP のボリュームに置いたまま、AWS 側の MCP サーバ（Amazon Bedrock AgentCore のゲートウェイと、その先の AWS Lambda）が S3 Access Points で読みます。このリポジトリでは、Copilot Studio が MCP クライアントにあたります。
| 場面 | 内容 | このページの確認 |
|---|---|---|
| 規程や製品 FAQ への質問応答 | 部門の共有に置かれた文書を、エージェントが引用つきで答える | 試していない（理由: 時間） |
| 文書の一覧と読み取り | エージェントが、アクセスポイントのキーの一覧と中身の取得をツールとして呼ぶ（[ユースケース](../../../docs/use-cases.md)の N3 に近い構成） | 試していない（理由: 時間） |
| 利用者ごとの絞り込み | 呼び出した利用者の所属に応じて、返す文書を変える | 試していない（理由: 時間） |
## Copilot から FSx for ONTAP のデータを使う経路の比較
Microsoft 側の入口は 4 つあります。[選び方](../../../docs/how-to-choose.md)と同じく、各経路の制約を同じ項目で並べ、推す経路にも制約を書きます。どの経路も、このリポジトリでは FSx for ONTAP に対して動かしていません。
| 項目 | Copilot Studio の MCP ツール（このページ） | Microsoft 365 Copilot の federated connectors（MCP 利用。自組織で作る形式） | Microsoft 365 Copilot の File Share コネクタ | OneLake のショートカットと Foundry IQ |
|---|---|---|---|---|
| FSx for ONTAP 側の入口 | S3 Access Points（AWS 側の MCP サーバが読む） | 同じ MCP サーバを使う。S3 Access Points | SMB の共有（Windows ファイル共有として） | S3 Access Points（S3 互換のショートカット） |
| Microsoft 側の利用者 | Copilot Studio で作ったエージェント | Microsoft 365 Copilot Chat、エージェント、Researcher など | Microsoft Search と Microsoft 365 Copilot | Foundry のエージェント |
| データの所在 | FSx for ONTAP に残る。MCP サーバの実装による（索引を持つかは構成次第） | 外部データを Microsoft 365 に索引しない | Microsoft 365 に索引される | Fabric 側に参照が作られ、Foundry IQ が索引を持つ |
| 認可の単位 | OAuth 2.0 のトークンを受けた MCP サーバが判定する | 利用者の権限で呼ぶ。Microsoft Entra の SSO か OAuth 2.0 | Share ACL か NTFS ACL。ACL の利用者とグループは AD の管理下である必要がある | ショートカット由来の内容は、権限を考慮した検索の結果から除外される（プレビュー） |
| 更新の反映 | MCP サーバが都度読むなら即時。索引を挟むなら同期の時点 | 都度読むため、索引の更新待ちはない | フルクロールだけ。増分クロールはない | インデクサーの実行の時点。権限変更の反映に固定の時間はない |
| Microsoft 側のライセンス | Copilot Studio（試用、または単体の契約） | 利用者ごとの Microsoft 365 Copilot アドオン（または Microsoft 365 E7） | 検索の索引は Microsoft 365 のライセンスで足りる。Copilot の回答の根拠には Microsoft 365 Copilot アドオンが要る | Fabric、Azure AI Search、Foundry の契約 |
| 主な制約 | 下の「既知の制約」 | MCP サーバの送信元 IP を絞るときは、Microsoft 365 Copilot の固定の送信元 IP を許可する。管理者の承認と、利用者への公開範囲の設定が要る | 100 MB を超えるファイルは索引されない。接続ごとに共有は 20 件まで。エージェントを Windows ホストに置く | S3 互換のショートカットは、アクセスキーとシークレットだけに対応する |
| 確認水準 | `D`（接続方式）、動作は `C` | `D`（仕組み）、動作は `C` | `D`、動作は `C` | `D`、動作は `C` |
出典は末尾の表にあります。1 つの MCP サーバを、Copilot Studio のツールと Microsoft 365 Copilot の federated connectors の両方から呼べるかどうかは、確かめていません（理由: 時間。`C`）。両方の文書が、MCP サーバの URL と OAuth 2.0 を前提にしているため、同じゲートウェイを使い回せる可能性はあります。
## 前提
S3 Access Points の前提と上限は、Playbook（FSx-for-ONTAP-Adoption-Playbook。このリポジトリの上位の索引で、S3 Access Points の仕様と上限を持つ）の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。
AWS 側の構成（AgentCore のゲートウェイと、アクセスポイントを読む Lambda）の実装は、Serverless-Patterns（FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns。Lambda などによる後続のサーバーレス処理の実装を持つ、別のリポジトリ）の [AgentCore MCP ゲートウェイのツール定義](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns/blob/v10.0.0-portal-line-icons-and-deps/docs/agentcore-mcp-tools.md)にあります。その文書は別の MCP クライアント（Amazon Quick Suite）を呼び出し側にした構成です。呼び出し側が違うため、認証の設定は Copilot Studio 用に読み替えが要ります。
Copilot Studio の前提は、公式ドキュメントに次のとおり書かれています（`D`、2027-01-01）。
- MCP を使うには、生成オーケストレーション（generative orchestration）を有効にします。
- 試用版は、個人のメールアドレスでは拒否されることがあります。職場または学校のアカウントを使います。試用版は、エージェントを作ってテスト用のチャットで試せますが、公開はできません。
- Microsoft Teams 向けのプラン（Microsoft 365 の一部の契約に含まれる）は、生成オーケストレーションと Power Platform の有償コネクタを使えません。MCP を使うには、単体の Copilot Studio の契約を選びます。
- MCP サーバへの接続は Power Platform のコネクタを通るため、コネクタにかかるデータポリシーが、MCP サーバとそのツールにもかかります。
Microsoft 側の管理者の承認が要る場合があります。MCP のツールが、組織のポリシーで特定の利用者やグループに限られているときは、Microsoft 365 管理センターの承認が要ります。
## 構成と流れ
流れは次の 6 段です。Copilot Studio から MCP のエンドポイントまでは、公式ドキュメントで確認した内容です（`D`）。エンドポイントの先の Lambda が FSx for ONTAP を読む動作は、Copilot Studio からは動かしていません（`C`）。
1. 利用者が、Copilot Studio のエージェントに質問します。エージェントは、生成オーケストレーションで、MCP サーバの説明文から、そのツールを呼ぶかを決めます。
2. 初回は、Copilot Studio が OAuth 2.0 の認可コードフローで、利用者にサインインを求めます。認可サーバは、Amazon Cognito か Microsoft Entra ID などの IdP（ID を管理するサービス）です。
3. Copilot Studio が、Streamable 形式の MCP で、ゲートウェイの `/mcp` のエンドポイントを呼びます。SSE 形式は、2025 年 8 月以降サポートされません。
4. AgentCore のゲートウェイが、JWT（OAuth のアクセストークン）を検証します。トークンがないか不正なときは、`401` と、認可サーバの場所を示す `WWW-Authenticate` ヘッダを返します。
5. ゲートウェイが、ツールの呼び出しを AWS Lambda に渡します。利用者ごとの絞り込みをするなら、ゲートウェイの REQUEST インターセプター（Lambda の前処理）が、トークンの中の所属を読み、ツールの引数を置き換えます。
6. Lambda が、アクセスポイントのエイリアスを通して S3 の API で文書を読み、結果を返します。
AgentCore のゲートウェイへの認証は、JWT、IAM、認可を別の部品に任せる形式の 3 種類です。Copilot Studio の MCP の認証は、なし、API キー、OAuth 2.0 の 3 種類で、SigV4 による署名はありません。そのため、両方に共通する形式は、JWT と OAuth 2.0 です。認可を任せる形式の `NONE` は、ゲートウェイの外で認可と流量の制御を実装しない限り、本番で使わないよう AWS の文書が書いています。
IdP の選択を比べます。
| 項目 | Amazon Cognito | Microsoft Entra ID |
|---|---|---|
| 利点 | Serverless-Patterns の構成が Cognito を使う。第三者の手順がある（下の注） | Copilot Studio の利用者が、すでに持つアカウントで入れる |
| 制約 | Copilot Studio の利用者とは別のユーザープールが要る | 動的クライアント登録に対応しないとする第三者の記述があり、Manual で設定する（`C`） |
| AgentCore のゲートウェイとの組み合わせ | JWT の検証に使える（`D`） | AWS のブログが IdP の例に挙げる。Copilot Studio からの接続は未測定（`C`） |
第三者の手順（Cognito、OAuth 2.0 の Manual、MCP のプロトコル版 2025-03-26 を指定）が公開されています（[手順の記事](https://www.mr70.eu/posts/copilot-studio-aws-agentcore-gateway-cognito/)）。公式ドキュメントではなく、このリポジトリでは再現していません。
## 設定手順
公式ドキュメントで確認できた手順だけを書きます。Copilot Studio の画面の名称は、公式ドキュメントの英語の表記のままにします（`D`、2027-01-01）。
AWS 側
1. アクセスポイントを付けたボリュームと、アクセスポイントを読む Lambda を用意します。実装は Serverless-Patterns にあります。
2. IdP に、OAuth 2.0 の認可コードフローのアプリ（クライアント）を登録します。クライアントシークレットを発行し、リダイレクト URI は Copilot Studio が表示する値を、あとで登録します。
3. AgentCore のゲートウェイを、`CUSTOM_JWT` で作ります。設定するのは、IdP の `discoveryUrl`、許可するクライアント（`allowedClients`）、必要なら許可する範囲（`allowedScopes`）です（[AWS の文書](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-inbound-auth.html)）。
4. ゲートウェイの MCP のエンドポイント（`https://<gateway-id>.gateway.bedrock-agentcore.<region>.amazonaws.com/mcp`）を控えます。
Copilot Studio 側
5. 対象のエージェントで、Tools、Add a tool、New tool、Model Context Protocol の順に開きます。MCP のオンボーディングウィザードが開きます。
6. Server name、Server description、Server URL を入力します。説明文は、エージェントがこのサーバを呼ぶかを決める材料なので、何の文書を読めるかを簡潔に書きます。
7. 認証は OAuth 2.0 を選びます。種類は、Dynamic discovery、Dynamic、Manual の 3 つです。Dynamic discovery が使えるかは、IdP が動的クライアント登録に対応するかで決まります。このリポジトリでは確認していません（理由: 時間。`C`）。Manual では、Client ID、Client secret、Authorization URL、Token URL template、Refresh URL、Scopes を入力します。
8. Create を押すと、コールバック URL が表示されます。この URL を、手順 2 で登録した IdP のクライアントの、許可するリダイレクト URI に追加します。
9. Next、Create a new connection の順に進み、サインインします。Add to agent を選びます。
10. 使わないツールがあれば、エージェントのツールの画面で Allow all をオフにして、必要なものだけをオンにします。変更を反映するには Publish が要ります。
## 確認手順
未測定です（理由: 時間）。次の順に確かめます。各項目の結果は、日付と版とともに、測定記録に残します。
1. 成功するはずの対照: 公式ドキュメントが参照実装として挙げる MCP サーバ（[CopilotStudioSamples の search-species-resources-typescript](https://github.com/microsoft/CopilotStudioSamples/tree/main/extensibility/mcp/search-species-resources-typescript)）を、手順 5 から 10 と同じ方法でエージェントに接続し、ツールが呼べることを確かめます。ここで失敗するなら、Copilot Studio のテナントか手順の問題で、FSx for ONTAP とは無関係です。
2. ゲートウェイの単体の確認: 認証なしで `/mcp` に POST し、`401` と `WWW-Authenticate` ヘッダが返ることを確かめます（[AWS のブログ](https://aws.amazon.com/blogs/machine-learning/building-a-secure-auth-code-flow-setup-using-agentcore-gateway-with-mcp-clients/)が同じ確認を挙げています）。トークンを付けた `tools/list` が成功することも確かめます。
3. Copilot Studio のテスト用チャットで、全員が読める文書についての質問に、アクセスポイントの文書が出典として返ることを確かめます。
4. 利用者ごとの絞り込み: 所属の違う 2 人の利用者で、特定のグループだけの文書についての質問をして、返る文書が変わることを確かめます。
5. 反映の確認: 元の文書を書き換えるか削除して、回答が変わるまでの時間を測ります。MCP サーバが都度読む構成か、索引を挟む構成かを、結果に書きます。
6. 大きな結果: 結果が長いときの切り詰めとエラーの出方を記録します（公式ドキュメントの既知の問題に挙がっています）。
## 既知の制約
公式ドキュメントに書かれている Copilot Studio の制約です（`D`、2027-01-01）。
- トランスポートは Streamable だけです。
- MCP のプロンプトは使えません。ツールとリソースだけです。リソースは、MCP サーバのツールの出力として設定されたものだけが使えます。
- ツールの入力スキーマで、型が複数の配列になっているものは、途中で切り詰められます。参照型の入力を持つツールは、一覧から外れます。列挙型の入力は文字列として扱われます。
- 大きなツールの結果は、切り詰められるか、トークンの上限のエラーになります。MCP サーバが返す量を減らします。
- ツールの追加、削除、名前の変更は、コネクタを再公開しても、エージェントの一覧に反映されるまで 12 時間から 24 時間かかることがあります。手動の更新はできません。
- 接続先の MCP サーバが変えたツールの内容は、エージェントに自動で反映されます。信頼できる運営者のサーバだけに接続します。
記録も出典もまだない項目です。
- Copilot Studio から、AgentCore のゲートウェイの公開エンドポイントへ届くか。送信元の IP を絞る場合の、Copilot Studio の送信元の範囲（`C`）。
- Copilot Studio が、ゲートウェイが返す認可サーバの案内（`.well-known/oauth-protected-resource`）を使って、Dynamic discovery で接続できるか（`C`）。
- Microsoft Entra ID のトークンを、ゲートウェイの JWT の検証と、Lambda 側の絞り込みに使えるか。トークンの中の所属を表す項目の名前は、IdP によって違います（`C`）。
- 他リポジトリの実測は、AgentCore Runtime からアクセスポイントを読めたこと、Amazon Bedrock の Managed Knowledge Base の S3 コネクタがアクセスポイントのエイリアスを読めなかったことを記録しています（[Playbook のノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/agent-access-routes-after-reinvent-2026.md)、2026-12-04、`us-east-1`）。このリポジトリでは再実行していません。
このリポジトリが 2027-01-01 に Playbook と各 Spoke（17 リポジトリ、`origin/main`）を検索したところ、Copilot から FSx for ONTAP のデータを読んだ実測の記録は見つかりませんでした。関連するのは、Playbook の判断表の 1 行（[AI エージェントサービスのデータ経路](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/decision-trees/ai-agent-service-data-access.md)。詳細ページは未作成）です。Serverless-Patterns で該当したのは、比較表に Copilot を挙げる機能要望の文書と、GitHub Copilot を挙げる MCP サーバの一覧で、どちらも Copilot Studio が FSx for ONTAP のデータを読む内容ではありません。検索の結果は[他のリポジトリの確認結果](../../../docs/other-results.md)に載せ、Playbook の[検証結果の所在の索引](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)が、他のテーマの記録の場所を案内します。
S3 Access Points 側の制約は、Playbook にあります。AWS の公式チュートリアルは、Amazon Bedrock Knowledge Bases が読むアクセスポイントのネットワーク起点を Internet とし、1 文書の上限を 50 MB とします（[チュートリアル](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/tutorial-build-rag-with-bedrock.html)、`D`、2027-01-01）。MCP サーバの先で Knowledge Bases を使うときの前提です。
## 選び方
| 項目 | 内容 |
|---|---|
| 向く場面 | Microsoft 365 の利用者に、Copilot Studio で作った専用のエージェントを渡し、FSx for ONTAP の文書を答えの根拠にしたい場面。AWS 側に MCP サーバを置ける組織。試していない（理由: 時間） |
| 制約 | 「既知の制約」と、経路の比較の表を参照。試していない（理由: 時間） |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |
## 後片付けと戻し方
- Copilot Studio: エージェントのツールの画面で、MCP サーバのツールを外し、Publish します。接続（connection）と、作ったコネクタを削除します。
- IdP: アプリ（クライアント）を無効にしてから削除し、発行したトークンを失効させます。
- AgentCore: ゲートウェイと、インターセプター、Lambda を削除します。
- 試用版: 期限が切れると、エージェントは最長 90 日間動き続けると書かれています。不要ならエージェントを削除します。
## 確認水準と出典
| 項目 | 水準 | 出典 |
|---|---|---|
| Copilot Studio の MCP 接続方式と認証の種類 | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/mcp-add-existing-server-to-agent（2027-01-01） |
| MCP のツールとリソースへの対応、生成オーケストレーションの要件 | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/agent-extend-action-mcp（2027-01-01） |
| ツールの絞り込みと公開 | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/mcp-add-components-to-agent（2027-01-01） |
| MCP の既知の問題 | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/mcp-troubleshooting（2027-01-01） |
| 試用版とライセンス | `D` | https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions（2027-01-01） |
| AgentCore のゲートウェイの認証の種類 | `D` | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-inbound-auth.html（2027-01-01） |
| ゲートウェイのインターセプター | `D` | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-interceptors.html（2027-01-01） |
| Amazon Bedrock Knowledge Bases とアクセスポイントの条件 | `D` | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/tutorial-build-rag-with-bedrock.html（2027-01-01） |
| Microsoft 365 Copilot の federated connectors（MCP 利用） | `D` | https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/federated-connectors-overview 、https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/set-up-custom-federated-connectors（2027-01-01） |
| federated connectors のライセンスの前提 | `D` | https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/prerequisites（2027-01-01） |
| File Share コネクタ | `D` | https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/fileshare-connector（2027-01-01） |
| OneLake の権限とショートカット | `D` | https://learn.microsoft.com/en-us/azure/search/search-indexer-onelake-permissions 、https://learn.microsoft.com/en-us/fabric/onelake/create-s3-compatible-shortcut（2027-01-01） |
| Copilot Studio から FSx for ONTAP の文書を読む動作 | `C` | - |
| Microsoft Entra ID のトークンでの利用者ごとの絞り込み | `C` | - |
| federated connectors と Copilot Studio での MCP サーバの共用 | `C` | - |
