import boto3
from datetime import datetime, timedelta
import logging
from typing import List, Dict

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def get_role_last_used(client, role_name: str) -> datetime:
    """Get the last time an IAM role was used."""
    try:
        response = client.get_role(RoleName=role_name)
        role_last_used = response['Role'].get('RoleLastUsed', {}).get('LastUsedDate')
        return role_last_used
    except Exception as e:
        logger.error(f"Error getting last used date for role {role_name}: {str(e)}")
        return None

def delete_unused_roles(days_threshold: int = 90) -> List[str]:
    """Delete IAM roles that haven't been used in the specified days."""
    client = boto3.client('iam')
    deleted_roles = []

    try:
        paginator = client.get_paginator('list_roles')
        for page in paginator.paginate():
            for role in page['Roles']:
                role_name = role['RoleName']
                last_used = get_role_last_used(client, role_name)
                
                if not last_used or \
                   (datetime.now(last_used.tzinfo) - last_used).days > days_threshold:
                    logger.info(f"Deleting unused role: {role_name}")
                    try:
                        # Delete role policies first
                        policies = client.list_role_policies(RoleName=role_name)
                        for policy in policies['PolicyNames']:
                            client.delete_role_policy(
                                RoleName=role_name,
                                PolicyName=policy
                            )
                        
                        # Delete attached policies
                        attached_policies = client.list_attached_role_policies(
                            RoleName=role_name
                        )
                        for policy in attached_policies['AttachedPolicies']:
                            client.detach_role_policy(
                                RoleName=role_name,
                                PolicyArn=policy['PolicyArn']
                            )
                        
                        # Delete the role
                        client.delete_role(RoleName=role_name)
                        deleted_roles.append(role_name)
                    except Exception as e:
                        logger.error(f"Error deleting role {role_name}: {str(e)}")

    except Exception as e:
        logger.error(f"Error listing IAM roles: {str(e)}")

    return deleted_roles

def lambda_handler(event, context) -> Dict:
    """AWS Lambda handler for cleaning up unused IAM roles."""
    try:
        deleted_roles = delete_unused_roles()
        return {
            'statusCode': 200,
            'body': {
                'deleted_roles': deleted_roles,
                'count': len(deleted_roles)
            }
        }
    except Exception as e:
        logger.error(f"Error in lambda_handler: {str(e)}")
        return {
            'statusCode': 500,
            'body': {'error': str(e)}
        }
