import React, { useState, useEffect } from "react";
import { X } from "lucide-react";

const ConfigPanel = ({ node, onConfigUpdate, onClose }) => {
  const [config, setConfig] = useState(node.data.config || {});

  useEffect(() => {
    setConfig(node.data.config || {});
  }, [node]);

  const handleChange = (key, value) => {
    const newConfig = { ...config, [key]: value };
    setConfig(newConfig);
    onConfigUpdate(node.id, newConfig);
  };

  const renderConfig = () => {
    switch (node.type) {
      case "userQuery":
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Query Placeholder
              </label>
              <input
                type="text"
                value={config.placeholder || ""}
                onChange={(e) => handleChange("placeholder", e.target.value)}
                placeholder="Enter your question..."
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              />
            </div>
          </div>
        );

      case "knowledgeBase":
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Upload Document (PDF)
              </label>
              <input
                type="file"
                accept=".pdf"
                onChange={(e) => {
                  const file = e.target.files[0];
                  if (file) handleChange("uploadedFile", file.name);
                }}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
              />
              {config.uploadedFile && (
                <p className="text-xs text-green-600 mt-1">
                  ✓ {config.uploadedFile}
                </p>
              )}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Embedding Model
              </label>
              <select
                value={config.embeddingModel || "openai"}
                onChange={(e) => handleChange("embeddingModel", e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
              >
                <option value="openai">OpenAI Embeddings</option>
                <option value="gemini">Gemini Embeddings</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Chunk Size
              </label>
              <input
                type="number"
                value={config.chunkSize || 500}
                onChange={(e) => handleChange("chunkSize", e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Top K Results
              </label>
              <input
                type="number"
                value={config.topK || 3}
                onChange={(e) => handleChange("topK", e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
              />
            </div>
          </div>
        );

      case "llmEngine":
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                LLM Model
              </label>
              <select
                value={config.model || "models/gemini-2.5-flash"}
                onChange={(e) => handleChange("model", e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
              >
                <option value="models/gemini-2.5-flash">
                  Gemini 2.5 Flash (Free, Fast)
                </option>
                <option value="models/gemini-2.5-pro">
                  Gemini 2.5 Pro (Free, Better Quality)
                </option>
                <option value="models/gemini-2.0-flash">
                  Gemini 2.0 Flash (Free)
                </option>
                <option value="gpt-3.5-turbo">GPT-3.5 Turbo (OpenAI)</option>
                <option value="gpt-4">GPT-4 (OpenAI)</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Temperature
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={config.temperature || 0.7}
                onChange={(e) =>
                  handleChange("temperature", parseFloat(e.target.value))
                }
                className="w-full"
              />
              <span className="text-xs text-gray-600">
                {config.temperature || 0.7}
              </span>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Custom Prompt (Optional)
              </label>
              <textarea
                value={config.customPrompt || ""}
                onChange={(e) => handleChange("customPrompt", e.target.value)}
                placeholder="You are a helpful assistant..."
                rows="4"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
              />
            </div>
            <div>
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={config.useWebSearch || false}
                  onChange={(e) =>
                    handleChange("useWebSearch", e.target.checked)
                  }
                  className="rounded"
                />
                <span className="text-sm text-gray-700">
                  Enable Web Search (SerpAPI)
                </span>
              </label>
            </div>
          </div>
        );

      case "output":
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Output Type
              </label>
              <select
                value={config.outputType || "text"}
                onChange={(e) => handleChange("outputType", e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500"
              >
                <option value="text">Text</option>
                <option value="markdown">Markdown</option>
                <option value="json">JSON</option>
              </select>
            </div>
          </div>
        );

      default:
        return <p className="text-gray-600">No configuration available</p>;
    }
  };

  return (
    <div className="w-80 bg-white border-l border-gray-200 p-4 overflow-y-auto">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-bold text-gray-800">Configuration</h2>
        <button onClick={onClose} className="text-gray-500 hover:text-gray-700">
          <X size={20} />
        </button>
      </div>

      <div className="mb-4 p-3 bg-gray-50 rounded-lg">
        <p className="text-sm font-semibold text-gray-700">{node.data.label}</p>
        <p className="text-xs text-gray-500 mt-1">ID: {node.id}</p>
      </div>

      {renderConfig()}
    </div>
  );
};

export default ConfigPanel;
