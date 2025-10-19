import React from "react";
import { MessageSquare, Database, Brain, Monitor } from "lucide-react";

const components = [
  {
    type: "userQuery",
    label: "User Query",
    icon: MessageSquare,
    description: "Accepts user input",
    color: "bg-blue-500",
  },
  {
    type: "knowledgeBase",
    label: "Knowledge Base",
    icon: Database,
    description: "Document processing & RAG",
    color: "bg-purple-500",
  },
  {
    type: "llmEngine",
    label: "LLM Engine",
    icon: Brain,
    description: "AI processing with GPT/Gemini",
    color: "bg-green-500",
  },
  {
    type: "output",
    label: "Output",
    icon: Monitor,
    description: "Display results",
    color: "bg-orange-500",
  },
];

const ComponentPanel = () => {
  const onDragStart = (event, nodeType) => {
    event.dataTransfer.setData("application/reactflow", nodeType);
    event.dataTransfer.effectAllowed = "move";
  };

  return (
    <div className="w-64 bg-white border-r border-gray-200 p-4 overflow-y-auto">
      <h2 className="text-lg font-bold text-gray-800 mb-4">Components</h2>

      <div className="space-y-3">
        {components.map((component) => {
          const Icon = component.icon;
          return (
            <div
              key={component.type}
              draggable
              onDragStart={(e) => onDragStart(e, component.type)}
              className="bg-gray-50 rounded-lg p-3 cursor-move hover:shadow-md transition border border-gray-200"
            >
              <div className="flex items-start gap-3">
                <div className={`${component.color} text-white p-2 rounded-lg`}>
                  <Icon size={20} />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-sm text-gray-800">
                    {component.label}
                  </h3>
                  <p className="text-xs text-gray-600 mt-1">
                    {component.description}
                  </p>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="mt-6 p-3 bg-green-50 rounded-lg border border-green-200">
        <p className="text-xs text-green-800">
          <strong>Tip:</strong> Drag components to the canvas and connect them
          to build your workflow
        </p>
      </div>
    </div>
  );
};

export default ComponentPanel;
