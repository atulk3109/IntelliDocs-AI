
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
  timeout: 300000,
});

export const getHealth = async () => {
  const response = await api.get("/health");
  return response.data;
};

export const getDocuments = async () => {
  const response = await api.get("/documents");
  return response.data;
};

export const uploadDocument = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post("/upload", formData);
  return response.data;
};

export const askQuestion = async (
  question,
  conversationId = null
) => {
  const response = await api.post("/chat", {
    question,
    top_k: 5,
    conversation_id: conversationId,
  });

  return response.data;
};

export const deleteDocument = async (filename) => {
  const response = await api.delete(
    `/documents/${encodeURIComponent(filename)}`
  );

  return response.data;
};
export const getConversations = async () => {
  const response = await api.get("/conversations");
  return response.data;
};

export const getConversation = async (id) => {
  const response = await api.get(`/conversations/${id}`);
  return response.data;
};

export const deleteConversation = async (id) => {
  const response = await api.delete(`/conversations/${id}`);
  return response.data;
};