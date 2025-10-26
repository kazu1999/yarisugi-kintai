variable "region" {
  type    = string
  default = "ap-northeast-1"
}

variable "stage" {
  type    = string
  default = "dev"
}

variable "name_prefix" {
  type    = string
  default = "kintai"
}

# build beforehand: backend/dist を含む backend 直下をZIP（node_modules同梱）
variable "lambda_source_dir" {
  type    = string
  default = "../../backend"
}

variable "lambda_zip_path" {
  type    = string
  default = "./lambda.zip"
}

variable "jwt_secret" {
  type    = string
  default = "dev-secret"
}

variable "spreadsheet_id" {
  type    = string
  default = "1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ"
}

variable "google_client_email" {
  type    = string
  default = ""
}

variable "google_private_key" {
  type    = string
  default = ""
}
