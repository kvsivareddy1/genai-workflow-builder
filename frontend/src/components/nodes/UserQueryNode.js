import React from "react";
import { Handle, Position } from "reactflow";
import { MessageSquare } from "lucide-react";

const UserQueryNode = ({ data }) => {
  return (
    <div className="bg-white rounded-lg shadow-lg border-2 border-blue-500 p-4 min-w-[200px]">
      <div className="flex items-center gap-2 mb-2">
        <div className="bg-blue-500 text-white p-2 rounded">
          <MessageSquare size={16} />
        </div>
        <div className="font-semibold text-gray-800">User Query</div>
      </div>
      <div className="text-xs text-gray-600">Entry point for user input</div>
      <Handle
        type="source"
        position={Position.Right}
        className="w-3 h-3 bg-blue-500"
      />
    </div>
  );
};

export default UserQueryNode;
