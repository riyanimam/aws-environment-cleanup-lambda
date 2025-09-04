import boto3
from datetime import datetime, timedelta
import logging
from typing import List, Dict

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def get_lambda_last_invocation(client, function_name: str) -> datetime:
    """Get the last invocation time of a Lambda function."""
    try:
        metrics = client.get_function_metrics(
            FunctionName=function_name,
            StartTime=datetime.now() - timedelta(days=90)
        )
        if not metrics.get('Invocations'):
            return None
        return metrics['LastInvocation']
    except Exception as e:
        logger.error(f"Error getting metrics for {function_name}: {str(e)}")
        return None

def delete_unused_lambdas(days_threshold: int = 90) -> List[str]:
    """Delete Lambda functions that haven't been invoked in the specified days."""
    client = boto3.client('lambda')
    cloudwatch = boto3.client('cloudwatch')
    deleted_functions = []

    try:
        paginator = client.get_paginator('list_functions')
        for page in paginator.paginate():
            for function in page['Functions']:
                function_name = function['FunctionName']
                last_invocation = get_lambda_last_invocation(client, function_name)
                
                if not last_invocation or \
                   (datetime.now() - last_invocation).days > days_threshold:
                    logger.info(f"Deleting unused Lambda: {function_name}")
                    try:
                        client.delete_function(FunctionName=function_name)
                        deleted_functions.append(function_name)
                    except Exception as e:
                        logger.error(f"Error deleting {function_name}: {str(e)}")

    except Exception as e:
        logger.error(f"Error listing Lambda functions: {str(e)}")

    return deleted_functions

def lambda_handler(event, context) -> Dict:
    """AWS Lambda handler for cleaning up unused Lambda functions."""
    try:
        deleted_functions = delete_unused_lambdas()
        return {
            'statusCode': 200,
            'body': {
                'deleted_functions': deleted_functions,
                'count': len(deleted_functions)
            }
        }
    except Exception as e:
        logger.error(f"Error in lambda_handler: {str(e)}")
        return {
            'statusCode': 500,
            'body': {'error': str(e)}
        }
