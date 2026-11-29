variable "region" {
  description = "AWS region for every resource in this lab."
  type        = string
  default     = "ap-south-1"
}

variable "name_prefix" {
  description = "Prefix for resource names."
  type        = string
  default     = "pl-lab"
}

# Risk knobs: a pull request that changes one of these is a good review target.

variable "lambda_timeout_seconds" {
  description = "Worker function timeout."
  type        = number
  default     = 90
}

variable "queue_visibility_timeout" {
  description = "SQS visibility timeout. Should be at least the Lambda timeout."
  type        = number
  default     = 60
}

variable "max_receive_count" {
  description = "Receives before a message moves to the dead-letter queue."
  type        = number
  default     = 3
}
