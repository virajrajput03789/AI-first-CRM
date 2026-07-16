import { configureStore } from '@reduxjs/toolkit';
import interactionFormReducer from './interactionFormSlice';
import chatReducer from './chatSlice';

export const store = configureStore({
  reducer: {
    interactionForm: interactionFormReducer,
    chat: chatReducer,
  },
});
