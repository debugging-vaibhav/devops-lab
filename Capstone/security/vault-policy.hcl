# Least-privilege CI/CD secret policy for CloudLedger
path "secret/data/capstone-vaibhav/cloudledger" {
  capabilities = ["read"]
}
path "secret/metadata/capstone-vaibhav/cloudledger" {
  capabilities = ["read"]
}
