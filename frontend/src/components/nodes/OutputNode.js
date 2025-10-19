import React from "react";
import { Handle, Position } from "reactflow";
import { Monitor } from "lucide-react";

const OutputNode = ({ data }) => {
  return (
    <div className="bg-white rounded-lg shadow-lg border-2 border-orange-500 p-4 min-w-[200px]">
      <div className="flex items-center gap-2 mb-2">
        <div className="bg-orange-500 text-white p-2 rounded">
          <Monitor size={16} />
        </div>
        <div className="font-semibold text-gray-800">Output</div>
      </div>
      <div className="text-xs text-gray-600">Display final results</div>
      <Handle
        type="target"
        position={Position.Left}
        className="w-3 h-3 bg-orange-500"
      />
    </div>
  );
};

export default OutputNode;
