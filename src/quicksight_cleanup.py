import boto3
from datetime import datetime, timedelta
import logging
from typing import List, Dict

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def get_user_last_access(client, user_name: str, account_id: str) -> datetime:
    """Get the last access time of a QuickSight user."""
    try:
        response = client.describe_user(
            UserName=user_name,
            AwsAccountId=account_id,
            Namespace='default'
        )
        return response['User'].get('LastAccessTime')
    except Exception as e:
        logger.error(f"Error getting last access for user {user_name}: {str(e)}")
        return None

def delete_unused_users(days_threshold: int = 90) -> List[str]:
    """Delete QuickSight users that haven't accessed in the specified days."""
    client = boto3.client('quicksight')
    sts = boto3.client('sts')
    account_id = sts.get_caller_identity()['Account']
    deleted_users = []

    try:
        paginator = client.get_paginator('list_users')
        for page in paginator.paginate(
            AwsAccountId=account_id,
            Namespace='default'
        ):
            for user in page['UserList']:
                user_name = user['UserName']
                last_access = get_user_last_access(client, user_name, account_id)
                
                if not last_access or \
                   (datetime.now(last_access.tzinfo) - last_access).days > days_threshold:
                    logger.info(f"Deleting inactive user: {user_name}")
                    try:
                        client.delete_user(
                            UserName=user_name,
                            AwsAccountId=account_id,
                            Namespace='default'
                        )
                        deleted_users.append(user_name)
                    except Exception as e:
                        logger.error(f"Error deleting user {user_name}: {str(e)}")

    except Exception as e:
        logger.error(f"Error listing QuickSight users: {str(e)}")

    return deleted_users

def lambda_handler(event, context) -> Dict:
    """AWS Lambda handler for cleaning up inactive QuickSight users."""
    try:
        deleted_users = delete_unused_users()
        return {
            'statusCode': 200,
            'body': {
                'deleted_users': deleted_users,
                'count': len(deleted_users)
            }
        }
    except Exception as e:
        logger.error(f"Error in lambda_handler: {str(e)}")
        return {
            'statusCode': 500,
            'body': {'error': str(e)}
        }
