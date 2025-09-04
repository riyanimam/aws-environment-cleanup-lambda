import json
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Callable

# Import the cleanup modules
from lambda_cleanup import lambda_handler as cleanup_lambdas
from iam_cleanup import lambda_handler as cleanup_iam
from quicksight_cleanup import lambda_handler as cleanup_quicksight

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Register cleanup functions
CLEANUP_FUNCTIONS: Dict[str, Callable] = {
    'lambda': cleanup_lambdas,
    'iam': cleanup_iam,
    'quicksight': cleanup_quicksight
}

def execute_cleanup(cleanup_type: str, event: Dict) -> Dict:
    """Execute a specific cleanup function."""
    try:
        if cleanup_type not in CLEANUP_FUNCTIONS:
            raise ValueError(f"Unknown cleanup type: {cleanup_type}")
        
        return CLEANUP_FUNCTIONS[cleanup_type](event, None)
    except Exception as e:
        logger.error(f"Error in {cleanup_type} cleanup: {str(e)}")
        return {
            'statusCode': 500,
            'body': {
                'cleanup_type': cleanup_type,
                'error': str(e)
            }
        }

def lambda_handler(event, context) -> Dict:
    """Main Lambda handler that orchestrates all cleanup operations."""
    # Get cleanup types from event or run all by default
    cleanup_types = event.get('cleanup_types', list(CLEANUP_FUNCTIONS.keys()))
    results = []

    # Run cleanup functions in parallel
    with ThreadPoolExecutor() as executor:
        future_to_cleanup = {
            executor.submit(execute_cleanup, cleanup_type, event): cleanup_type
            for cleanup_type in cleanup_types
        }
        
        for future in future_to_cleanup:
            cleanup_type = future_to_cleanup[future]
            try:
                result = future.result()
                results.append({
                    'cleanup_type': cleanup_type,
                    'result': result
                })
            except Exception as e:
                logger.error(f"Error in cleanup {cleanup_type}: {str(e)}")
                results.append({
                    'cleanup_type': cleanup_type,
                    'error': str(e)
                })

    return {
        'statusCode': 200,
        'body': {
            'results': results,
            'cleanup_types_executed': cleanup_types
        }
    }

if __name__ == "__main__":
    # For local testing
    test_event = {'cleanup_types': ['lambda', 'iam', 'quicksight']}
    print(json.dumps(lambda_handler(test_event, None), indent=2))
