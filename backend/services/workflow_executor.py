from typing import Dict, Any, List, Optional
from services.knowledge_base import KnowledgeBaseService
from services.llm_service import LLMService

class WorkflowExecutor:
    def __init__(self, kb_service: KnowledgeBaseService, llm_service: LLMService):
        self.kb_service = kb_service
        self.llm_service = llm_service
    
    async def execute(self, query: str, workflow: Dict[str, Any]) -> str:
        """Execute the workflow based on connected nodes"""
        try:
            nodes = workflow.get("nodes", [])
            edges = workflow.get("edges", [])
            
            path = self._build_execution_path(nodes, edges)
            
            context = None
            llm_config = {}
            
            for node in path:
                node_type = node.get("type")
                node_config = node.get("data", {}).get("config", {})
                
                if node_type == "userQuery":
                    pass
                
                elif node_type == "knowledgeBase":
                    top_k = int(node_config.get("topK", 3))
                    context = self.kb_service.query(query, top_k=top_k)
                
                elif node_type == "llmEngine":
                    llm_config = {
                        "model": node_config.get("model", "gpt-3.5-turbo"),
                        "temperature": float(node_config.get("temperature", 0.7)),
                        "custom_prompt": node_config.get("customPrompt"),
                        "use_web_search": node_config.get("useWebSearch", False)
                    }
            
            response = self.llm_service.generate_response(
                query=query,
                context=context,
                **llm_config
            )
            
            return response
        
        except Exception as e:
            raise Exception(f"Workflow execution error: {str(e)}")
    
    def _build_execution_path(self, nodes: List[Dict], edges: List[Dict]) -> List[Dict]:
        """Build execution path from workflow graph"""
        
        if not nodes:
            raise Exception("No nodes in workflow")
        
        start_node = None
        for node in nodes:
            if node.get("type") == "userQuery":
                start_node = node
                break
        
        if not start_node:
            raise Exception("No userQuery node found")
        
        path = [start_node]
        current_id = start_node["id"]
        
        while True:
            next_edge = None
            for edge in edges:
                if edge.get("source") == current_id:
                    next_edge = edge
                    break
            
            if not next_edge:
                break

            target_id = next_edge.get("target")
            target_node = None
            for node in nodes:
                if node["id"] == target_id:
                    target_node = node
                    break
            
            if target_node:
                path.append(target_node)
                current_id = target_id
            else:
                break
        
        return path