output "region" {
  value       = var.region
  description = "AWS region"
}

output "cluster_name" {
  value       = module.eks.cluster_name
  description = "EKS cluster name"
}

output "ecr_repository_url" {
  value       = aws_ecr_repository.ml_demo.repository_url
  description = "ECR repository URL to push the app image"
}

