import React from "react";
import { Handle, Position } from "reactflow";
import { Brain } from "lucide-react";

const LLMEngineNode = ({ data }) => {
  return (
    <div className="bg-white rounded-lg shadow-lg border-2 border-green-500 p-4 min-w-[200px]">
      <div className="flex items-center gap-2 mb-2">
        <div className="bg-green-500 text-white p-2 rounded">
          <Brain size={16} />
        </div>
        <div className="font-semibold text-gray-800">LLM Engine</div>
      </div>
      <div className="text-xs text-gray-600">AI processing with GPT/Gemini</div>
      <Handle
        type="target"
        position={Position.Left}
        className="w-3 h-3 bg-green-500"
      />
      <Handle
        type="source"
        position={Position.Right}
        className="w-3 h-3 bg-green-500"
      />
    </div>
  );
};

export default LLMEngineNode;
