import { httpsCallable } from "firebase/functions";
import { functions } from "./firebase";

export const sendMessageToAgent = async (message, sessionId) => {
  try {
    const chatFunction = httpsCallable(functions, 'chat_with_agent');
    const result = await chatFunction({ text: message, sessionId });
    return result.data;
  } catch (error) {
    console.error("Chat error:", error);
    throw error;
  }
};
