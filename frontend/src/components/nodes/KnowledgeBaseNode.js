import React from "react";
import { Handle, Position } from "reactflow";
import { Database } from "lucide-react";

const KnowledgeBaseNode = ({ data }) => {
  return (
    <div className="bg-white rounded-lg shadow-lg border-2 border-purple-500 p-4 min-w-[200px]">
      <div className="flex items-center gap-2 mb-2">
        <div className="bg-purple-500 text-white p-2 rounded">
          <Database size={16} />
        </div>
        <div className="font-semibold text-gray-800">Knowledge Base</div>
      </div>
      <div className="text-xs text-gray-600">Document processing & RAG</div>
      <Handle
        type="target"
        position={Position.Left}
        className="w-3 h-3 bg-purple-500"
      />
      <Handle
        type="source"
        position={Position.Right}
        className="w-3 h-3 bg-purple-500"
      />
    </div>
  );
};

export default KnowledgeBaseNode;
