output "orders_queue_url" {
  value = aws_sqs_queue.orders.id
}

output "events_topic_arn" {
  value = aws_sns_topic.events.arn
}

output "worker_function_name" {
  value = aws_lambda_function.worker.function_name
}

output "api_security_group_id" {
  value = aws_security_group.api.id
}

output "db_security_group_id" {
  value = aws_security_group.db.id
}
