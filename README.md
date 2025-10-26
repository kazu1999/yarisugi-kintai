# 勤怠システム（React + Vite / AWS Lambda + API Gateway + DynamoDB）

## 概要
- フロント: `frontend/`（React + Vite + TypeScript）
- バックエンド: `backend/`（Serverless Framework + AWS Lambda + API Gateway + DynamoDB, Node.js 20 + TypeScript）
- インフラ（Terraform）: `infra/terraform/`

このリポジトリは、勤怠登録（現場・日勤/夜勤・日付）と集計PDFプレビュー（Google スプレッドシート）を行うデモ実装です。

## 必要要件
- Node.js v18 以上（推奨: v20）
- npm v9 以上
- AWS CLI 設定済み（`aws configure`）
- Terraform v1.6+（Terraform で構築する場合）
- 任意: Google サービスアカウント（レポート書き込みを行う場合）

## 環境変数
バックエンドは以下の環境変数を使用します（`backend/serverless.yml` 参照）。
- `JWT_SECRET`: JWT 署名用シークレット。未設定時は `dev-secret` が使われます（デモ用途のみ）。
- `USERS_TABLE`, `SITES_TABLE`, `ATTENDANCE_TABLE`: Serverless により自動命名・注入。
- Google 連携（任意）
  - `GOOGLE_CLIENT_EMAIL`
  - `GOOGLE_PRIVATE_KEY`（改行は `\n` で渡す）
  - `SPREADSHEET_ID`（未設定時はデフォルトのテンプレートIDを使用）

フロントエンドは以下を使用します。
- `VITE_API_BASE`: API のベースURL（例: `http://localhost:3000` or `https://xxxx.execute-api.ap-northeast-1.amazonaws.com`）

## セットアップ
```bash
# ルートから
# バックエンド依存関係
npm --prefix backend install
# フロントエンド依存関係
npm --prefix frontend install
```

## ローカル開発
### バックエンド（Serverless Offline）
```bash
cd backend
npm run build
npx serverless offline --noPrependStageInUrl
# => http://localhost:3000
```

### フロントエンド（Vite）
```bash
cd frontend
# API のURLを .env.local に設定（例）
echo 'VITE_API_BASE=http://localhost:3000' > .env.local
npm run dev
# => http://localhost:5173
```

## 使い方（フロー）
1. ユーザー登録（任意：管理画面等がないためAPIで登録）
2. ログインして JWT を取得
3. サイト（現場）一覧取得／（管理者は）追加・削除
4. 勤怠登録（当日や指定日に「日勤」または「夜勤」）
5. レポート（集計）プレビュー

### API エンドポイント（概要）
- 認証
  - `POST /auth/register` name, email, password [, role]
  - `POST /auth/login` email, password → `{ token }`
- サイト
  - `GET /sites` 一覧（認証不要）
  - `POST /sites` 追加（管理者のみ）
  - `DELETE /sites?id=...` 削除（管理者のみ）
- 勤怠
  - `GET /attendance?month=YYYY-MM` ログインユーザーの指定月の勤怠（クエリに `email` 指定も可）
  - `POST /attendance` `{ siteId, date: 'YYYY-MM-DD', shift: 'day'|'night' }` 追加（要認証）
  - `DELETE /attendance?date=YYYY-MM-DD` 削除（要認証）
- レポート
  - `GET /report/preview?gid=シートGID[&sheetId=...&scale=...&portrait=...]` PDF プレビュー（Base64）

Authorization: ログイン後はフロントまたは手動で `Authorization: Bearer <token>` を付与してください。

### 動作確認（例: curl）
```bash
# 1) ユーザー登録
curl -sS -X POST http://localhost:3000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"name":"Taro","email":"taro@example.com","password":"pass"}'

# 2) ログイン → token 取得
TOKEN=$(curl -sS -X POST http://localhost:3000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"taro@example.com","password":"pass"}' | jq -r .token)

# 3) サイト一覧
curl -sS http://localhost:3000/sites | jq .

# 4) 勤怠登録（例：日勤）
curl -sS -X POST http://localhost:3000/attendance \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"siteId":"site-1","date":"2025-10-26","shift":"day"}'

# 5) 指定月の勤怠取得
curl -sS "http://localhost:3000/attendance?month=2025-10" -H "Authorization: Bearer $TOKEN" | jq .
```

## デプロイ
### Serverless Framework を直接使用
```bash
cd backend
npm run build
npm run deploy # 事前に AWS 認証が必要
```
- デプロイ先リージョン: `ap-northeast-1`
- API エンドポイントは Serverless の出力を確認

### Terraform を使った構築（任意）
`infra/terraform/` ディレクトリ内で以下を実行します。
```bash
# 1) バックエンドをビルド（dist/ 作成）
cd backend && npm run build && cd -

# 2) Terraform
cd infra/terraform
terraform init
terraform apply \
  -var="stage=dev" \
  -var="name_prefix=attendance" \
  -var="jwt_secret=任意のシークレット"
```
主な作成物:
- DynamoDB: users / sites / attendance
- Lambda 関数: auth / sites / attendance / report
- API Gateway(HTTP) + CORS
- IAM ロール/ポリシー

### Vercel でフロントエンドを公開
バックエンド（API）は AWS を利用し、フロント（`frontend/`）のみ Vercel にホスティングします。

1) 前提準備
- バックエンドをデプロイし、API のベースURLを用意（例: `https://xxxx.execute-api.ap-northeast-1.amazonaws.com`）
- CORS は本番では Vercel ドメインを許可する設定に調整推奨（`backend/serverless.yml`）

2) Vercel プロジェクト設定（ダッシュボード）
- Root Directory: `frontend`
- Framework Preset: Vite
- Install Command: `npm ci`（デフォルトでOK）
- Build Command: `npm run build`
- Output Directory: `dist`
- Environment Variables（Production / Preview それぞれに設定）
  - `VITE_API_BASE` = API のベースURL

3) SPA ルーティング対策（任意・推奨）
`frontend/vercel.json` を追加してリロード時の 404 を回避:
```json
{
  "rewrites": [
    { "source": "/(.*)", "destination": "/" }
  ]
}
```

4) CLI でのデプロイ（任意）
```bash
npm i -g vercel
vercel login
vercel --cwd frontend        # 初回デプロイ
vercel --cwd frontend --prod # 本番リリース
```

5) 動作確認
- Vercel の URL にアクセスし、ログイン→API 呼び出しが成功するかを確認
- CORS エラー時は
  - バックエンドの CORS 設定（許可オリジン）を Vercel ドメインへ限定
  - `VITE_API_BASE` の値を再確認

## トラブルシューティング
- TypeScript の型解決が効かない
  - `npm --prefix backend install` で型定義を再インストール
  - VSCode の TypeScript サーバーを再起動
- `GOOGLE_PRIVATE_KEY` の改行
  - `.env` では `\n` として渡し、アプリ側で `replace(/\\n/g, '\n')` して使用
- CORS エラー
  - `backend/serverless.yml` の `httpApi.cors.allowedOrigins` を調整

## ライセンス
本リポジトリはデモ用途です。運用利用時はセキュリティ・監査ログ・監視等の整備を行ってください。
