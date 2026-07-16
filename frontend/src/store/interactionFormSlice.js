import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  hcp_name: '',
  interaction_type: 'Meeting',
  date: new Date().toISOString().split('T')[0],
  time: new Date().toTimeString().split(' ')[0].substring(0, 5),
  attendees: [],
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: null,
  outcomes: '',
  follow_up_actions: [],
};

const interactionFormSlice = createSlice({
  name: 'interactionForm',
  initialState,
  reducers: {
    updateField: (state, action) => {
      const { field, value } = action.payload;
      state[field] = value;
    },
    addAttendee: (state, action) => {
      state.attendees.push(action.payload);
    },
    removeAttendee: (state, action) => {
      state.attendees = state.attendees.filter((_, i) => i !== action.payload);
    },
    addMaterial: (state, action) => {
      state.materials_shared.push(action.payload);
    },
    removeMaterial: (state, action) => {
      state.materials_shared = state.materials_shared.filter((_, i) => i !== action.payload);
    },
    addSample: (state, action) => {
      state.samples_distributed.push(action.payload);
    },
    removeSample: (state, action) => {
      state.samples_distributed = state.samples_distributed.filter((_, i) => i !== action.payload);
    },
    addFollowUp: (state, action) => {
      state.follow_up_actions.push(action.payload);
    },
    removeFollowUp: (state, action) => {
      state.follow_up_actions = state.follow_up_actions.filter((_, i) => i !== action.payload);
    },
    syncFromAgent: (state, action) => {
      const data = action.payload;
      if (data.hcp_name) state.hcp_name = data.hcp_name;
      if (data.interaction_type) {
        // Find matching enum
        const typeStr = data.interaction_type.toLowerCase();
        const mapping = {
          'meeting': 'Meeting',
          'call': 'Call',
          'email': 'Email',
          'conference': 'Conference',
          'sample drop': 'Sample Drop'
        };
        state.interaction_type = mapping[typeStr] || 'Meeting';
      }
      if (data.topics) state.topics_discussed = data.topics;
      if (data.topics_discussed) state.topics_discussed = data.topics_discussed;
      if (data.sentiment) state.sentiment = data.sentiment;
      if (data.outcomes) state.outcomes = data.outcomes;
      
      // Additional fields if the agent returns them
      if (data.materials) {
        state.materials_shared = data.materials.filter(m => m.type === 'brochure').map(m => m.material_name);
        state.samples_distributed = data.materials.filter(m => m.type === 'sample').map(m => ({
          name: m.material_name,
          quantity: m.quantity || 1,
          batch_no: m.batch_no || ''
        }));
      }
      if (data.attendees) {
         state.attendees = data.attendees.map(a => a.attendee_name || a);
      }
      if (data.follow_up_actions) {
         state.follow_up_actions = data.follow_up_actions.map(f => ({
             action: f.action_text,
             due_date: f.due_date ? f.due_date.split('T')[0] : '',
             assignee: f.assignee || 'Self'
         }));
      }
    },
    resetForm: () => initialState
  },
});

export const { 
  updateField, 
  addAttendee, 
  removeAttendee,
  addMaterial,
  removeMaterial,
  addSample,
  removeSample,
  addFollowUp,
  removeFollowUp,
  syncFromAgent,
  resetForm
} = interactionFormSlice.actions;

export default interactionFormSlice.reducer;
