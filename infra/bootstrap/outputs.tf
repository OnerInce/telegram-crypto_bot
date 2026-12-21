# Needed once, to move this stack's state into the new bucket. See README.md.
output "state_bucket" {
  value     = aws_s3_bucket.state.bucket
  sensitive = true
}
