# AWS 構成ガイド

このドキュメントは、本プロジェクトの AWS 構成（Serverless Framework + API Gateway + Lambda + DynamoDB）について説明します。

## 全体像
- リージョン: `ap-northeast-1`
- API: API Gateway (HTTP API / CORS 有効)
- コンピュート: AWS Lambda (Node.js 20)
- データストア: DynamoDB 3テーブル
  - `USERS_TABLE`（PK: `email`）
  - `SITES_TABLE`（PK: `siteId`）
  - `ATTENDANCE_TABLE`（PK: `userId`, SK: `date`）
- 認証: JWT（`JWT_SECRET` 環境変数で署名）
- レポート: 任意で Google Sheets API に書き込み（サービスアカウント）

## Serverless 構成
定義: `backend/serverless.yml`

- 環境変数
  - `USERS_TABLE`, `SITES_TABLE`, `ATTENDANCE_TABLE` はステージ付きで自動命名
  - `JWT_SECRET` は `.env` または環境で注入（未設定時は `dev-secret`）
- 関数とルート
  - `register` → `POST /auth/register`
  - `login` → `POST /auth/login`
  - `sites` → `ANY /sites`
  - `attendance` → `ANY /attendance`
  - `report` → `GET /report/preview`
- CORS
  - `allowedOrigins: ['*']`（必要に応じてフロントのドメインに制限）

## DynamoDB テーブル設計
- `USERS_TABLE`
  - PK: `email`（S）
  - 値: `userId`, `name`, `passwordHash`, `role`, `createdAt`
- `SITES_TABLE`
  - PK: `siteId`（S）
  - 値: `name`, `dayRate`, `nightRate`, `createdAt`
- `ATTENDANCE_TABLE`
  - PK: `userId`（S）, SK: `date`（S, 例: `YYYY-MM-DD`）
  - 値: `siteId`, `shift`（`day`/`night`）

## 環境変数（Lambda）
- 認証
  - `JWT_SECRET`
- Google Sheets（任意）
  - `GOOGLE_CLIENT_EMAIL`
  - `GOOGLE_PRIVATE_KEY`（改行は `\n`）
  - `SPREADSHEET_ID`（未設定時はデフォルト利用）

## デプロイ手順
### Serverless Framework
```bash
cd backend
npm run build
npm run deploy
```
- 成功後、API の URL が表示されます。
- フロントの `.env` に `VITE_API_BASE` を設定してください。

### Terraform（任意）
`infra/terraform/` を用いて API, Lambda, DynamoDB, IAM を構築します。
```bash
cd backend && npm run build && cd -
cd infra/terraform
terraform init
terraform apply \
  -var="stage=dev" \
  -var="name_prefix=attendance" \
  -var="jwt_secret=任意のシークレット"
```
- `outputs.tf` に API エンドポイントやテーブル名を出力する設計にしておくと便利です。

## セキュリティ/運用の留意点
- `JWT_SECRET` は AWS Systems Manager Parameter Store もしくは Secrets Manager で安全に管理
- CORS は本番では許可オリジンをフロントドメインに限定
- DynamoDB の IAM ポリシーは最小権限に設定（テーブルごと・操作ごとに制限）
- CloudWatch Logs の保持期間を設定しコスト最適化
- エラーハンドリングと監視（アラーム）を設定
- 本番では `ATTENDANCE_TABLE` 集計用に GSI を導入検討（例: `date` プレフィックス集計やサイト集計）

## 障害対応・トラブルシュート
- 500 エラーが頻発
  - CloudWatch Logs で Lambda のスタックトレースを確認
  - IAM 設定/環境変数の不足をチェック
- CORS エラー
  - API Gateway の CORS 設定とフロントの `VITE_API_BASE` を確認
- Google 連携失敗
  - サービスアカウントの鍵形式（改行）やスプレッドシートの共有権限を確認

## 参考
- Serverless Framework: https://www.serverless.com/
- AWS Lambda: https://docs.aws.amazon.com/lambda/
- DynamoDB: https://docs.aws.amazon.com/amazondynamodb/
- API Gateway (HTTP API): https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api.html
