import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  messages: [
    {
      id: 'welcome-1',
      role: 'assistant',
      content: "Log interaction details here (e.g., 'Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure') or ask for help."
    }
  ],
  isLoading: false,
  interactionId: null
};

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    addMessage: (state, action) => {
      state.messages.push({
        id: Date.now().toString() + '-' + Math.random().toString(36).substr(2, 5),
        ...action.payload
      });
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
    setInteractionId: (state, action) => {
      state.interactionId = action.payload;
    },
    clearChat: () => initialState
  },
});

export const { addMessage, setLoading, setInteractionId, clearChat } = chatSlice.actions;

export default chatSlice.reducer;
