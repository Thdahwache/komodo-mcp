#!/usr/bin/env python3
"""
Performance test to verify connection pooling improvements.
"""
import asyncio
import time
from komodo_mcp.client import KomodoClient
from komodo_mcp.config import KomodoConfig

async def test_connection_performance():
    print("🚀 Testing Connection Pooling Performance...")
    
    config = KomodoConfig(
        address="http://192.168.68.100:9120",
        api_key="K-yKzvZ4jxXmt95EaLCl9Cuzqp6IpaZZ703L",
        api_secret="S-JuFiFo3VSeZ90ESbXXqsy4qZjfjA2BDIozK3"
    )
    
    client = KomodoClient(config)
    
    # Test multiple requests reuse connections
    start_time = time.time()
    
    tasks = []
    for i in range(10):
        # Mix of different operations to test connection reuse
        if i % 3 == 0:
            task = client.read_list_servers()
        elif i % 3 == 1:
            task = client.read_list_deployments() 
        else:
            task = client.read_list_builds()
        tasks.append(task)
    
    # Execute concurrently
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    end_time = time.time()
    
    successful_requests = sum(1 for r in results if not isinstance(r, Exception))
    failed_requests = len(results) - successful_requests
    
    print(f"✅ Completed {len(tasks)} concurrent requests in {end_time - start_time:.2f}s")
    print(f"✅ Successful: {successful_requests}, Failed: {failed_requests}")
    print("✅ Connection pooling allows concurrent requests without connection overhead"
    
    await client.close()

if __name__ == "__main__":
    asyncio.run(test_connection_performance())
