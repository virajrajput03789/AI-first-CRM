import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { 
  updateField, 
  addAttendee, 
  removeAttendee,
  addMaterial,
  removeMaterial,
  addSample,
  removeSample,
  addFollowUp,
  removeFollowUp
} from '../store/interactionFormSlice';
import { Mic, X, Plus } from 'lucide-react';
import axios from 'axios';

const LogInteractionForm = () => {
  const dispatch = useDispatch();
  const formState = useSelector(state => state.interactionForm);
  
  const [newAttendee, setNewAttendee] = useState('');
  const [newMaterial, setNewMaterial] = useState('');
  const [sampleName, setSampleName] = useState('');
  const [sampleQty, setSampleQty] = useState(1);
  const [actionText, setActionText] = useState('');
  const [actionDue, setActionDue] = useState('');

  const handleChange = (e) => {
    dispatch(updateField({ field: e.target.name, value: e.target.value }));
  };

  const handleSave = async () => {
    try {
      const payload = {
        hcp_id: 1, // hardcoded for demo, normally would look up from formState.hcp_name
        interaction_type: formState.interaction_type,
        date_time: new Date(`${formState.date}T${formState.time}`).toISOString(),
        topics_discussed: formState.topics_discussed,
        sentiment: formState.sentiment,
        outcomes: formState.outcomes,
        source: 'form',
        materials: [
          ...formState.materials_shared.map(m => ({ material_name: m, type: 'brochure' })),
          ...formState.samples_distributed.map(s => ({ material_name: s.name, type: 'sample', quantity: s.quantity }))
        ],
        attendees: formState.attendees.map(a => ({ attendee_name: a })),
        follow_up_actions: formState.follow_up_actions.map(f => ({
          action_text: f.action,
          due_date: f.due_date ? new Date(f.due_date).toISOString() : null,
          assignee: f.assignee
        }))
      };
      
      const res = await axios.post('http://localhost:8000/interactions', payload);
      alert('Interaction logged successfully! ID: ' + res.data.id);
    } catch (err) {
      alert('Failed to save interaction');
      console.error(err);
    }
  };

  return (
    <div className="flex flex-col h-full bg-white text-sm">
      <div className="p-6 border-b border-gray-200">
        <h1 className="text-xl font-semibold text-gray-800">Log HCP Interaction</h1>
      </div>
      
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        
        {/* Basic Info */}
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-1">
            <label className="font-medium text-gray-700">HCP Name</label>
            <input 
              name="hcp_name"
              value={formState.hcp_name}
              onChange={handleChange}
              placeholder="Search HCP..."
              className="w-full p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white focus:ring-2 focus:ring-blue-500 outline-none"
            />
          </div>
          <div className="space-y-1">
            <label className="font-medium text-gray-700">Interaction Type</label>
            <select 
              name="interaction_type"
              value={formState.interaction_type}
              onChange={handleChange}
              className="w-full p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white focus:ring-2 focus:ring-blue-500 outline-none"
            >
              <option>Meeting</option>
              <option>Call</option>
              <option>Email</option>
              <option>Conference</option>
              <option>Sample Drop</option>
            </select>
          </div>
        </div>

        {/* Date & Time */}
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-1">
            <label className="font-medium text-gray-700">Date</label>
            <input 
              type="date"
              name="date"
              value={formState.date}
              onChange={handleChange}
              className="w-full p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white focus:ring-2 focus:ring-blue-500 outline-none"
            />
          </div>
          <div className="space-y-1">
            <label className="font-medium text-gray-700">Time</label>
            <input 
              type="time"
              name="time"
              value={formState.time}
              onChange={handleChange}
              className="w-full p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white focus:ring-2 focus:ring-blue-500 outline-none"
            />
          </div>
        </div>

        {/* Attendees */}
        <div className="space-y-2">
          <label className="font-medium text-gray-700">Attendees</label>
          <div className="flex flex-wrap gap-2 mb-2">
            {formState.attendees.map((attendee, idx) => (
              <span key={idx} className="inline-flex items-center px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-xs">
                {attendee}
                <button onClick={() => dispatch(removeAttendee(idx))} className="ml-2 text-blue-500 hover:text-blue-700"><X size={12} /></button>
              </span>
            ))}
          </div>
          <div className="flex gap-2">
            <input 
              value={newAttendee}
              onChange={e => setNewAttendee(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter' && newAttendee) {
                  e.preventDefault();
                  dispatch(addAttendee(newAttendee));
                  setNewAttendee('');
                }
              }}
              placeholder="Add attendee..."
              className="flex-1 p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white focus:ring-2 focus:ring-blue-500 outline-none"
            />
            <button 
              onClick={() => { if(newAttendee) { dispatch(addAttendee(newAttendee)); setNewAttendee(''); } }}
              className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300 transition"
            >
              Add
            </button>
          </div>
        </div>

        {/* Topics Discussed */}
        <div className="space-y-1">
          <div className="flex justify-between items-end mb-1">
            <label className="font-medium text-gray-700">Topics Discussed</label>
            <button className="text-blue-600 hover:text-blue-800 text-xs flex items-center font-medium">
              <Mic size={14} className="mr-1" />
              Summarize from Voice Note <span className="text-gray-400 font-normal ml-1">(Requires Consent)</span>
            </button>
          </div>
          <textarea 
            name="topics_discussed"
            value={formState.topics_discussed}
            onChange={handleChange}
            rows={3}
            className="w-full p-3 border border-gray-300 rounded-md bg-gray-50 focus:bg-white focus:ring-2 focus:ring-blue-500 outline-none"
            placeholder="Key discussion points..."
          />
        </div>

        {/* Materials & Samples */}
        <div className="grid grid-cols-2 gap-6">
          <div className="space-y-2">
             <label className="font-medium text-gray-700">Materials Shared</label>
             <div className="flex flex-wrap gap-2 mb-2">
               {formState.materials_shared.map((mat, idx) => (
                 <span key={idx} className="inline-flex items-center px-2 py-1 bg-gray-100 text-gray-700 rounded-md text-xs border border-gray-200">
                   {mat}
                   <button onClick={() => dispatch(removeMaterial(idx))} className="ml-1 text-gray-400 hover:text-gray-600"><X size={12} /></button>
                 </span>
               ))}
             </div>
             <div className="flex gap-2">
                <input 
                  value={newMaterial}
                  onChange={e => setNewMaterial(e.target.value)}
                  placeholder="Add material..."
                  className="flex-1 p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white text-xs"
                />
                <button 
                  onClick={() => { if(newMaterial) { dispatch(addMaterial(newMaterial)); setNewMaterial(''); } }}
                  className="px-2 py-1 bg-gray-200 rounded-md hover:bg-gray-300"
                >
                  <Plus size={16} />
                </button>
             </div>
          </div>
          <div className="space-y-2">
             <label className="font-medium text-gray-700">Samples Distributed</label>
             <div className="space-y-2 mb-2">
               {formState.samples_distributed.map((samp, idx) => (
                 <div key={idx} className="flex justify-between items-center p-2 bg-gray-100 rounded-md text-xs border border-gray-200">
                   <span>{samp.name} (Qty: {samp.quantity})</span>
                   <button onClick={() => dispatch(removeSample(idx))} className="text-gray-400 hover:text-gray-600"><X size={12} /></button>
                 </div>
               ))}
             </div>
             <div className="flex gap-2">
                <input 
                  value={sampleName}
                  onChange={e => setSampleName(e.target.value)}
                  placeholder="Sample name..."
                  className="flex-[2] p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white text-xs"
                />
                <input 
                  type="number"
                  value={sampleQty}
                  onChange={e => setSampleQty(e.target.value)}
                  className="flex-1 p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white text-xs"
                  min="1"
                />
                <button 
                  onClick={() => { if(sampleName) { dispatch(addSample({name: sampleName, quantity: parseInt(sampleQty)})); setSampleName(''); setSampleQty(1); } }}
                  className="px-2 py-1 bg-gray-200 rounded-md hover:bg-gray-300"
                >
                  <Plus size={16} />
                </button>
             </div>
          </div>
        </div>

        {/* Sentiment */}
        <div className="space-y-2 pt-2 border-t border-gray-100">
          <label className="font-medium text-gray-700">Observed/Inferred HCP Sentiment</label>
          <div className="flex gap-4">
            {[
              { id: 'positive', icon: '🙂', label: 'Positive', color: 'text-green-600', activeClass: 'border-purple-500 bg-purple-50 ring-1 ring-purple-500' },
              { id: 'neutral', icon: '😐', label: 'Neutral', color: 'text-gray-600', activeClass: 'border-purple-500 bg-purple-50 ring-1 ring-purple-500' },
              { id: 'negative', icon: '🙁', label: 'Negative', color: 'text-red-600', activeClass: 'border-purple-500 bg-purple-50 ring-1 ring-purple-500' }
            ].map(s => (
              <label 
                key={s.id} 
                className={`flex items-center p-3 border rounded-lg cursor-pointer transition-all flex-1 justify-center gap-2 ${formState.sentiment === s.id ? s.activeClass : 'border-gray-200 hover:bg-gray-50'}`}
              >
                <input 
                  type="radio" 
                  name="sentiment" 
                  value={s.id} 
                  checked={formState.sentiment === s.id}
                  onChange={handleChange}
                  className="sr-only" 
                />
                <span className="text-xl">{s.icon}</span>
                <span className="font-medium">{s.label}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Outcomes */}
        <div className="space-y-1">
          <label className="font-medium text-gray-700">Outcomes</label>
          <textarea 
            name="outcomes"
            value={formState.outcomes}
            onChange={handleChange}
            rows={2}
            className="w-full p-3 border border-gray-300 rounded-md bg-gray-50 focus:bg-white focus:ring-2 focus:ring-blue-500 outline-none"
            placeholder="Key outcomes or agreements..."
          />
        </div>

        {/* Follow-up Actions */}
        <div className="space-y-2 pt-2 border-t border-gray-100">
          <label className="font-medium text-gray-700">Follow-up Actions</label>
          <div className="space-y-2 mb-3">
             {formState.follow_up_actions.map((act, idx) => (
               <div key={idx} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg border border-gray-200">
                 <div>
                    <p className="font-medium text-gray-800">{act.action}</p>
                    <p className="text-xs text-gray-500">Due: {act.due_date} • Assignee: {act.assignee}</p>
                 </div>
                 <button onClick={() => dispatch(removeFollowUp(idx))} className="text-red-400 hover:text-red-600"><X size={16} /></button>
               </div>
             ))}
          </div>
          <div className="flex gap-2">
            <input 
              value={actionText}
              onChange={e => setActionText(e.target.value)}
              placeholder="Action text..."
              className="flex-[2] p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white text-sm"
            />
            <input 
              type="date"
              value={actionDue}
              onChange={e => setActionDue(e.target.value)}
              className="flex-1 p-2 border border-gray-300 rounded-md bg-gray-50 focus:bg-white text-sm"
            />
            <button 
              onClick={() => { if(actionText) { dispatch(addFollowUp({action: actionText, due_date: actionDue, assignee: 'Self'})); setActionText(''); setActionDue(''); } }}
              className="px-4 py-2 bg-blue-100 text-blue-700 font-medium rounded-md hover:bg-blue-200"
            >
              Add Action
            </button>
          </div>
        </div>

      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200 bg-gray-50 flex justify-end gap-3">
        <button className="px-5 py-2 font-medium text-gray-600 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition">Cancel</button>
        <button onClick={handleSave} className="px-5 py-2 font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition shadow-sm">Save / Log Interaction</button>
      </div>

    </div>
  );
};

export default LogInteractionForm;
