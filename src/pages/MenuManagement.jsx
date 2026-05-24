import React, { useState, useEffect } from 'react';
import { getMenuItems, addMenuItem, updateMenuItem, deleteMenuItem } from '../services/api';

const MenuManagement = () => {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isAdding, setIsAdding] = useState(false);
  const [formData, setFormData] = useState({ name: '', description: '', price: '', is_available: true });

  useEffect(() => {
    fetchItems();
  }, []);

  const fetchItems = async () => {
    try {
      const response = await getMenuItems();
      setItems(response.data);
    } catch (error) {
      console.error('Error fetching menu items:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await addMenuItem({ ...formData, price: parseFloat(formData.price) });
      setIsAdding(false);
      setFormData({ name: '', description: '', price: '', is_available: true });
      fetchItems();
    } catch (error) {
      console.error('Error creating item:', error);
    }
  };

  const handleToggleAvailability = async (item) => {
    try {
      await updateMenuItem(item.id, { is_available: !item.is_available });
      fetchItems();
    } catch (error) {
      console.error('Error updating item:', error);
    }
  };

  const handleDelete = async (id) => {
    if(window.confirm('Are you sure you want to remove this item?')) {
      try {
        await deleteMenuItem(id);
        fetchItems();
      } catch (error) {
        console.error('Error deleting item:', error);
      }
    }
  };

  if (loading) return <div className="p-8 text-center text-gray-500">Loading Menu...</div>;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h1 className="text-3xl font-bold text-gray-900">Menu Management</h1>
        <button 
          onClick={() => setIsAdding(!isAdding)}
          className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg font-medium transition duration-150 ease-in-out shadow-sm"
        >
          {isAdding ? 'Cancel' : '+ Add New Item'}
        </button>
      </div>

      {isAdding && (
        <div className="bg-white p-6 rounded-xl shadow-sm border border-indigo-100 mb-6">
          <h2 className="text-xl font-semibold mb-4 text-gray-800">Add New Item</h2>
          <form onSubmit={handleCreate} className="space-y-4">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
                <input required type="text" value={formData.name} onChange={e => setFormData({...formData, name: e.target.value})} className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 outline-none" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Price ($)</label>
                <input required type="number" step="0.01" min="0" value={formData.price} onChange={e => setFormData({...formData, price: e.target.value})} className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 outline-none" />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
              <textarea value={formData.description} onChange={e => setFormData({...formData, description: e.target.value})} rows="2" className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 outline-none"></textarea>
            </div>
            <div className="flex items-center">
              <input type="checkbox" id="available" checked={formData.is_available} onChange={e => setFormData({...formData, is_available: e.target.checked})} className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 rounded border-gray-300" />
              <label htmlFor="available" className="ml-2 block text-sm text-gray-900">Item is available for ordering</label>
            </div>
            <div className="pt-2">
              <button type="submit" className="w-full sm:w-auto bg-green-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-green-700 transition">Save Item</button>
            </div>
          </form>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {items.map(item => (
          <div key={item.id} className={`bg-white rounded-xl shadow-sm border ${item.is_available ? 'border-gray-200' : 'border-red-200 bg-red-50'} overflow-hidden transition-all duration-200 hover:shadow-md`}>
            <div className="p-6">
              <div className="flex justify-between items-start mb-2">
                <h3 className={`text-xl font-bold ${item.is_available ? 'text-gray-900' : 'text-gray-500 line-through'}`}>{item.name}</h3>
                <span className="bg-indigo-50 text-indigo-700 font-bold px-3 py-1 rounded-full text-sm">
                  ${item.price.toFixed(2)}
                </span>
              </div>
              <p className="text-gray-500 text-sm mb-4 h-10 overflow-hidden line-clamp-2">{item.description}</p>
              
              <div className="flex items-center justify-between mt-6 pt-4 border-t border-gray-100">
                <button 
                  onClick={() => handleToggleAvailability(item)}
                  className={`text-sm font-medium ${item.is_available ? 'text-amber-600 hover:text-amber-800' : 'text-green-600 hover:text-green-800'}`}
                >
                  Mark {item.is_available ? 'Unavailable' : 'Available'}
                </button>
                <button 
                  onClick={() => handleDelete(item.id)}
                  className="text-sm font-medium text-red-600 hover:text-red-800"
                >
                  Delete
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default MenuManagement;
