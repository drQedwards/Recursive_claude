#!/usr/bin/env python3
"""
Practical Example: AI Data Pipeline with Self-Referential Processing
==================================================================

This example demonstrates how the self-referential processor can be used
in real-world AI data infrastructure and web development scenarios.

Use Cases:
1. LLM Training Data Preprocessing
2. API Response Transformation
3. Hierarchical Configuration Processing
4. Nested Document Analysis
"""

import json
import re
import asyncio
from typing import Dict, List, Any, Union
from dataclasses import dataclass, field
from datetime import datetime

# Import our processor
from recursive_processor import SelfReferentialProcessor, ProcessingContext


@dataclass
class AIDataPipeline:
    """
    AI Data Pipeline using self-referential processing
    Demonstrates practical applications in AI infrastructure
    """
    
    def __init__(self):
        # Create specialized processors for different data types
        self.text_processor = SelfReferentialProcessor(max_depth=20, enable_caching=True)
        self.config_processor = SelfReferentialProcessor(max_depth=10, enable_caching=True)
        self.api_processor = SelfReferentialProcessor(max_depth=15, enable_caching=True)
        
        # Custom transformation rules
        self.tokenization_rules = {
            'sentence_split': r'[.!?]+',
            'word_split': r'\W+',
            'special_tokens': ['<START>', '<END>', '<UNK>', '<PAD>']
        }
        
        # API endpoint patterns
        self.api_patterns = {
            'url_validation': r'^https?://[^\s/$.?#].[^\s]*$',
            'email_validation': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone_validation': r'^\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}$'
        }
    
    def process_llm_training_data(self, training_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process hierarchical LLM training data with self-referential patterns
        """
        
        def custom_text_transformer(data: Any, context: ProcessingContext) -> Any:
            """Custom transformer for text data"""
            
            if isinstance(data, str) and len(data) > 0:
                # Tokenization with metadata
                tokens = self._tokenize_text(data)
                
                return {
                    'original_text': data,
                    'tokens': tokens,
                    'token_count': len(tokens),
                    'processing_metadata': {
                        'depth': context.depth,
                        'path': '/'.join(context.path),
                        'timestamp': datetime.now().isoformat()
                    }
                }
            
            elif isinstance(data, dict):
                # Add training metadata to dictionaries
                result = data.copy()
                result['_training_metadata'] = {
                    'processed_at': datetime.now().isoformat(),
                    'depth': context.depth,
                    'path': '/'.join(context.path),
                    'data_type': 'hierarchical_training_data'
                }
                return result
            
            elif isinstance(data, list):
                # Add batch information to lists
                return {
                    'batch_data': data,
                    'batch_size': len(data),
                    'batch_metadata': {
                        'depth': context.depth,
                        'path': '/'.join(context.path)
                    }
                }
            
            return data
        
        # Override the processor's transform method temporarily
        original_transform = self.text_processor._transform_data
        self.text_processor._transform_data = custom_text_transformer
        
        try:
            context = ProcessingContext(processing_mode="recursive")
            processed_data = self.text_processor(training_data, context)
            
            # Add pipeline metadata
            processed_data['_pipeline_info'] = {
                'processor_type': 'llm_training_pipeline',
                'processed_at': datetime.now().isoformat(),
                'metrics': self.text_processor.get_metrics()
            }
            
            return processed_data
            
        finally:
            # Restore original transform method
            self.text_processor._transform_data = original_transform
    
    def _tokenize_text(self, text: str) -> List[str]:
        """Tokenize text using defined rules"""
        # Simple tokenization for demonstration
        sentences = re.split(self.tokenization_rules['sentence_split'], text)
        tokens = []
        
        for sentence in sentences:
            if sentence.strip():
                words = re.split(self.tokenization_rules['word_split'], sentence.strip())
                tokens.extend([word.lower() for word in words if word.strip()])
        
        # Add special tokens
        return ['<START>'] + tokens + ['<END>']
    
    def process_api_responses(self, api_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process nested API responses with validation and transformation
        Demonstrates web development use case
        """
        
        def api_data_transformer(data: Any, context: ProcessingContext) -> Any:
            """Custom transformer for API response data"""
            
            if isinstance(data, str):
                # Validate and transform string data
                validated_data = {
                    'original_value': data,
                    'validation_results': self._validate_string_data(data),
                    'processing_path': '/'.join(context.path)
                }
                return validated_data
            
            elif isinstance(data, dict):
                # Add API metadata and validation
                result = data.copy()
                
                # Validate required fields based on context
                if 'user' in context.path:
                    result['_user_validation'] = self._validate_user_data(data)
                elif 'payment' in context.path:
                    result['_payment_validation'] = self._validate_payment_data(data)
                
                result['_api_metadata'] = {
                    'processed_at': datetime.now().isoformat(),
                    'endpoint_path': '/'.join(context.path),
                    'validation_status': 'processed'
                }
                
                return result
            
            elif isinstance(data, list):
                # Handle arrays with pagination info
                return {
                    'items': data,
                    'count': len(data),
                    'pagination': {
                        'total_items': len(data),
                        'processed_at': datetime.now().isoformat(),
                        'path': '/'.join(context.path)
                    }
                }
            
            return data
        
        # Override transformer
        original_transform = self.api_processor._transform_data
        self.api_processor._transform_data = api_data_transformer
        
        try:
            context = ProcessingContext(processing_mode="recursive")
            processed_data = self.api_processor(api_data, context)
            
            # Add API processing summary
            processed_data['_api_processing_summary'] = {
                'total_endpoints_processed': len([k for k in processed_data.keys() if not k.startswith('_')]),
                'processing_time': datetime.now().isoformat(),
                'validation_passed': True,  # Could be computed from validation results
                'metrics': self.api_processor.get_metrics()
            }
            
            return processed_data
            
        finally:
            self.api_processor._transform_data = original_transform
    
    def _validate_string_data(self, data: str) -> Dict[str, bool]:
        """Validate string data against common patterns"""
        return {
            'is_url': bool(re.match(self.api_patterns['url_validation'], data)),
            'is_email': bool(re.match(self.api_patterns['email_validation'], data)),
            'is_phone': bool(re.match(self.api_patterns['phone_validation'], data)),
            'is_empty': len(data.strip()) == 0,
            'contains_special_chars': bool(re.search(r'[<>\"\'&]', data))
        }
    
    def _validate_user_data(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate user data structure"""
        required_fields = ['id', 'email', 'name']
        validation = {
            'has_required_fields': all(field in user_data for field in required_fields),
            'field_validation': {}
        }
        
        for field in required_fields:
            if field in user_data:
                if field == 'email':
                    validation['field_validation'][field] = self._validate_string_data(user_data[field])['is_email']
                elif field == 'id':
                    validation['field_validation'][field] = isinstance(user_data[field], (int, str))
                else:
                    validation['field_validation'][field] = len(str(user_data[field]).strip()) > 0
        
        return validation
    
    def _validate_payment_data(self, payment_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate payment data structure"""
        required_fields = ['amount', 'currency', 'payment_method']
        validation = {
            'has_required_fields': all(field in payment_data for field in required_fields),
            'field_validation': {}
        }
        
        if 'amount' in payment_data:
            validation['field_validation']['amount'] = isinstance(payment_data['amount'], (int, float)) and payment_data['amount'] > 0
        
        if 'currency' in payment_data:
            validation['field_validation']['currency'] = payment_data['currency'].upper() in ['USD', 'EUR', 'GBP', 'JPY']
        
        return validation
    
    def process_hierarchical_config(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process hierarchical configuration with environment variable resolution
        Demonstrates configuration management use case
        """
        
        def config_transformer(data: Any, context: ProcessingContext) -> Any:
            """Transform configuration data with environment resolution"""
            
            if isinstance(data, str):
                # Resolve environment variables and configuration references
                resolved_value = self._resolve_config_value(data, context)
                
                return {
                    'original_value': data,
                    'resolved_value': resolved_value,
                    'config_path': '/'.join(context.path),
                    'requires_resolution': data != resolved_value
                }
            
            elif isinstance(data, dict):
                result = data.copy()
                result['_config_metadata'] = {
                    'config_section': '/'.join(context.path) or 'root',
                    'depth': context.depth,
                    'processed_at': datetime.now().isoformat(),
                    'inherits_from': self._get_inheritance_chain(context.path)
                }
                return result
            
            return data
        
        # Override transformer
        original_transform = self.config_processor._transform_data
        self.config_processor._transform_data = config_transformer
        
        try:
            context = ProcessingContext(processing_mode="recursive")
            processed_config = self.config_processor(config_data, context)
            
            # Add configuration summary
            processed_config['_config_summary'] = {
                'total_sections': self._count_config_sections(processed_config),
                'environment_variables_resolved': self._count_resolved_vars(processed_config),
                'configuration_valid': True,
                'processing_metrics': self.config_processor.get_metrics()
            }
            
            return processed_config
            
        finally:
            self.config_processor._transform_data = original_transform
    
    def _resolve_config_value(self, value: str, context: ProcessingContext) -> str:
        """Resolve configuration value with environment variables"""
        import os
        
        # Simple environment variable resolution
        if value.startswith('${') and value.endswith('}'):
            env_var = value[2:-1]
            return os.getenv(env_var, value)  # Return original if not found
        
        # Configuration reference resolution
        if value.startswith('config://'):
            # Simulate config reference resolution
            ref_path = value[9:]  # Remove 'config://'
            return f"RESOLVED:{ref_path}"
        
        return value
    
    def _get_inheritance_chain(self, path: List[str]) -> List[str]:
        """Get configuration inheritance chain"""
        if not path:
            return []
        
        # Simulate inheritance - each level inherits from parent
        chain = []
        for i in range(len(path)):
            parent_path = '/'.join(path[:i+1])
            chain.append(parent_path)
        
        return chain
    
    def _count_config_sections(self, config: Dict[str, Any]) -> int:
        """Count configuration sections"""
        count = 0
        
        def count_recursive(data):
            nonlocal count
            if isinstance(data, dict):
                if '_config_metadata' in data:
                    count += 1
                for value in data.values():
                    count_recursive(value)
            elif isinstance(data, list):
                for item in data:
                    count_recursive(item)
        
        count_recursive(config)
        return count
    
    def _count_resolved_vars(self, config: Dict[str, Any]) -> int:
        """Count resolved environment variables"""
        count = 0
        
        def count_recursive(data):
            nonlocal count
            if isinstance(data, dict):
                if 'requires_resolution' in data and data['requires_resolution']:
                    count += 1
                for value in data.values():
                    count_recursive(value)
            elif isinstance(data, list):
                for item in data:
                    count_recursive(item)
        
        count_recursive(config)
        return count


# Example usage and demonstration
def demo_ai_data_pipeline():
    """Demonstrate the AI data pipeline with realistic examples"""
    
    pipeline = AIDataPipeline()
    
    print("="*60)
    print("AI DATA PIPELINE DEMONSTRATION")
    print("="*60)
    
    # 1. LLM Training Data Processing
    print("\n1. LLM Training Data Processing")
    print("-" * 40)
    
    training_data = {
        "dataset_name": "conversation_data",
        "conversations": [
            {
                "conversation_id": "conv_001",
                "messages": [
                    {
                        "role": "user",
                        "content": "Hello! How are you today? I'm learning about AI."
                    },
                    {
                        "role": "assistant", 
                        "content": "I'm doing well, thank you! AI is a fascinating field with many applications."
                    }
                ]
            },
            {
                "conversation_id": "conv_002",
                "messages": [
                    {
                        "role": "user",
                        "content": "Can you explain recursion?"
                    },
                    {
                        "role": "assistant",
                        "content": "Recursion is when a function calls itself to solve a problem."
                    }
                ]
            }
        ],
        "metadata": {
            "version": "1.0",
            "quality_score": 0.95,
            "language": "en"
        }
    }
    
    processed_training = pipeline.process_llm_training_data(training_data)
    print("Training data processed successfully!")
    print(f"Pipeline metrics: {json.dumps(processed_training['_pipeline_info']['metrics'], indent=2)}")
    
    # 2. API Response Processing
    print("\n2. API Response Processing")
    print("-" * 40)
    
    api_response = {
        "users": [
            {
                "id": 123,
                "name": "John Doe",
                "email": "john.doe@example.com",
                "phone": "+1-555-123-4567",
                "profile": {
                    "website": "https://johndoe.com",
                    "bio": "Software developer",
                    "settings": {
                        "notifications": True,
                        "privacy": "public"
                    }
                }
            },
            {
                "id": 124,
                "name": "Jane Smith",
                "email": "jane.smith@example.com",
                "phone": "555-987-6543",
                "profile": {
                    "website": "https://janesmith.dev",
                    "bio": "AI researcher",
                    "settings": {
                        "notifications": False,
                        "privacy": "private"
                    }
                }
            }
        ],
        "payments": [
            {
                "payment_id": "pay_001",
                "amount": 99.99,
                "currency": "USD",
                "payment_method": "credit_card",
                "user_id": 123
            }
        ],
        "metadata": {
            "total_users": 2,
            "total_payments": 1,
            "api_version": "v2.1"
        }
    }
    
    processed_api = pipeline.process_api_responses(api_response)
    print("API response processed successfully!")
    print(f"Processing summary: {json.dumps(processed_api['_api_processing_summary'], indent=2)}")
    
    # 3. Configuration Processing
    print("\n3. Hierarchical Configuration Processing")
    print("-" * 40)
    
    config_data = {
        "app": {
            "name": "AI Data Processor",
            "version": "1.0.0",
            "environment": "${APP_ENV}",
            "database": {
                "host": "${DB_HOST}",
                "port": 5432,
                "name": "ai_data",
                "connection_string": "config://database/default_connection"
            },
            "ai": {
                "model_path": "${MODEL_PATH}",
                "max_tokens": 4096,
                "temperature": 0.7,
                "providers": {
                    "openai": {
                        "api_key": "${OPENAI_API_KEY}",
                        "model": "gpt-4"
                    },
                    "anthropic": {
                        "api_key": "${ANTHROPIC_API_KEY}",
                        "model": "claude-3"
                    }
                }
            }
        },
        "logging": {
            "level": "${LOG_LEVEL}",
            "format": "config://logging/default_format",
            "handlers": ["console", "file"]
        }
    }
    
    # Set some environment variables for demo
    import os
    os.environ.update({
        'APP_ENV': 'production',
        'DB_HOST': 'localhost',
        'LOG_LEVEL': 'INFO',
        'MODEL_PATH': '/models/ai_processor_v1'
    })
    
    processed_config = pipeline.process_hierarchical_config(config_data)
    print("Configuration processed successfully!")
    print(f"Config summary: {json.dumps(processed_config['_config_summary'], indent=2)}")
    
    print("\n" + "="*60)
    print("PIPELINE DEMONSTRATION COMPLETE")
    print("="*60)


async def demo_async_processing():
    """Demonstrate async processing capabilities"""
    
    print("\n" + "="*60)
    print("ASYNC PROCESSING DEMONSTRATION")
    print("="*60)
    
    pipeline = AIDataPipeline()
    
    # Simulate multiple async processing tasks
    tasks = []
    
    for i in range(3):
        data = {
            f"batch_{i}": {
                "data": [f"item_{j}" for j in range(10)],
                "metadata": {"batch_id": i, "size": 10}
            }
        }
        
        # Create async task for each batch
        task = pipeline.text_processor.process_async(data)
        tasks.append(task)
    
    # Process all batches concurrently
    results = await asyncio.gather(*tasks)
    
    print(f"Processed {len(results)} batches asynchronously")
    for i, result in enumerate(results):
        print(f"Batch {i} processed successfully")
    
    print("Async processing demonstration complete")


if __name__ == "__main__":
    # Run synchronous demonstration
    demo_ai_data_pipeline()
    
    # Run async demonstration
    print("\nStarting async demonstration...")
    asyncio.run(demo_async_processing())
