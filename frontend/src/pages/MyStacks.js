import React, { useState, useEffect } from "react";
import { Plus, ExternalLink } from "lucide-react";
import axios from "axios";

const MyStacks = ({ onEditStack }) => {
  const [stacks, setStacks] = useState([]);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newStack, setNewStack] = useState({ name: "", description: "" });

  useEffect(() => {
    loadStacks();
  }, []);

  const loadStacks = async () => {
    try {
      const response = await axios.get("http://localhost:8000/api/workflows");
      setStacks(response.data.workflows);
    } catch (error) {
      console.error("Error loading stacks:", error);
    }
  };

  const handleCreateStack = async () => {
    if (!newStack.name.trim()) {
      alert("Please enter a stack name");
      return;
    }

    try {
      const response = await axios.post("http://localhost:8000/api/workflows", {
        name: newStack.name,
        description: newStack.description,
        nodes: [],
        edges: [],
      });

      await loadStacks();

      setShowCreateModal(false);
      setNewStack({ name: "", description: "" });

      onEditStack(response.data.workflow_id);
    } catch (error) {
      console.error("Error creating stack:", error);
      alert("Failed to create stack");
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-8 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-green-500 text-white rounded-full w-10 h-10 flex items-center justify-center font-bold">
              G
            </div>
            <h1 className="text-xl font-bold text-gray-800">GenAI Stack</h1>
          </div>
          <div className="w-10 h-10 bg-purple-200 rounded-full flex items-center justify-center text-purple-600 font-semibold">
            S
          </div>
        </div>
      </header>

      <main className="container mx-auto px-8 py-12">
        <div className="flex items-center justify-between mb-8">
          <h2 className="text-3xl font-bold text-gray-900">My Stacks</h2>
          <button
            onClick={() => setShowCreateModal(true)}
            className="bg-green-500 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-600 transition flex items-center gap-2"
          >
            <Plus size={20} />
            New Stack
          </button>
        </div>

        {stacks.length === 0 ? (
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-12 max-w-md text-center">
              <h3 className="text-2xl font-bold text-gray-900 mb-4">
                Create New Stack
              </h3>
              <p className="text-gray-600 mb-6">
                Start building your generative AI apps with our essential tools
                and frameworks
              </p>
              <button
                onClick={() => setShowCreateModal(true)}
                className="bg-green-500 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-600 transition inline-flex items-center gap-2"
              >
                <Plus size={20} />
                New Stack
              </button>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {stacks.map((stack) => (
              <div
                key={stack.id}
                className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition"
              >
                <h3 className="text-lg font-bold text-gray-900 mb-2">
                  {stack.name}
                </h3>
                <p className="text-sm text-gray-600 mb-6 line-clamp-2">
                  {stack.description || "No description"}
                </p>
                <button
                  onClick={() => onEditStack(stack.id)}
                  className="w-full bg-gray-100 text-gray-700 px-4 py-2 rounded-lg font-medium hover:bg-gray-200 transition flex items-center justify-center gap-2"
                >
                  Edit Stack
                  <ExternalLink size={16} />
                </button>
              </div>
            ))}
          </div>
        )}
      </main>

      {showCreateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl shadow-2xl w-full max-w-md p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold text-gray-900">
                Create New Stack
              </h3>
              <button
                onClick={() => setShowCreateModal(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Name
                </label>
                <input
                  type="text"
                  value={newStack.name}
                  onChange={(e) =>
                    setNewStack({ ...newStack, name: e.target.value })
                  }
                  placeholder="Chat With PDF"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Description
                </label>
                <textarea
                  value={newStack.description}
                  onChange={(e) =>
                    setNewStack({ ...newStack, description: e.target.value })
                  }
                  placeholder="Chat with your pdf docs"
                  rows="4"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-3 mt-6">
              <button
                onClick={() => setShowCreateModal(false)}
                className="px-6 py-2 text-gray-700 hover:bg-gray-100 rounded-lg font-medium transition"
              >
                Cancel
              </button>
              <button
                onClick={handleCreateStack}
                className="px-6 py-2 bg-green-500 text-white rounded-lg font-semibold hover:bg-green-600 transition"
              >
                Create
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MyStacks;
