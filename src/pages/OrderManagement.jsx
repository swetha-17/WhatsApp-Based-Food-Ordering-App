import React, { useState, useEffect } from 'react';
import { getOrders, updateOrderStatus, cancelOrder } from '../services/api';

const OrderManagement = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchOrders();
    const interval = setInterval(fetchOrders, 10000); // refresh every 10s
    return () => clearInterval(interval);
  }, []);

  const fetchOrders = async () => {
    try {
      const response = await getOrders();
      // Sort by newest first
      const sortedOrders = response.data.sort((a,b) => new Date(b.created_at) - new Date(a.created_at));
      setOrders(sortedOrders);
    } catch (error) {
      console.error('Error fetching orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (id, newStatus) => {
    try {
      await updateOrderStatus(id, newStatus);
      fetchOrders();
    } catch (error) {
      console.error('Error updating status:', error);
    }
  };

  const handleCancel = async (id) => {
    if(window.confirm('Are you sure you want to cancel this order? It will send a cancellation message to the customer via WhatsApp.')) {
      try {
        await cancelOrder(id);
        fetchOrders();
      } catch (error) {
        console.error('Error cancelling order:', error);
      }
    }
  };

  const statusColors = {
    'pending': 'bg-yellow-100 text-yellow-800 border-yellow-200',
    'preparing': 'bg-blue-100 text-blue-800 border-blue-200',
    'out-for-delivery': 'bg-indigo-100 text-indigo-800 border-indigo-200',
    'delivered': 'bg-green-100 text-green-800 border-green-200',
    'canceled': 'bg-red-100 text-red-800 border-red-200'
  };

  const availableStatuses = ['pending', 'preparing', 'out-for-delivery', 'delivered'];

  if (loading) return <div className="p-8 text-center text-gray-500">Loading Orders...</div>;

  return (
    <div className="space-y-6">
      <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
        <h1 className="text-3xl font-bold text-gray-900">Order Management</h1>
        <p className="text-gray-500 mt-2">Manage customer orders and trigger WhatsApp notifications.</p>
      </div>

      <div className="grid grid-cols-1 gap-6">
        {orders.map(order => (
          <div key={order.id} className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <div className={`px-6 py-4 border-b ${statusColors[order.status]} bg-opacity-20 flex flex-col sm:flex-row justify-between items-start sm:items-center`}>
              <div>
                <h3 className="text-lg font-bold">Order #{order.id}</h3>
                <span className="text-sm font-medium">{new Date(order.created_at).toLocaleString()}</span>
              </div>
              <div className="mt-2 sm:mt-0">
                <span className={`px-3 py-1 rounded-full text-sm font-bold border ${statusColors[order.status]} bg-white uppercase tracking-wider`}>
                  {order.status}
                </span>
              </div>
            </div>
            
            <div className="p-6 grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Customer Details</h4>
                <p className="font-semibold text-gray-900 text-lg">{order.customer_name}</p>
                <div className="flex items-center text-gray-600 mt-1">
                  <svg className="w-4 h-4 mr-1 text-green-500" fill="currentColor" viewBox="0 0 24 24"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51a12.8 12.8 0 0 0-.57-.01c-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z"/></svg>
                  {order.whatsapp_number}
                </div>
              </div>

              <div>
                <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Order Items</h4>
                <ul className="space-y-2">
                  {order.items.map(item => (
                    <li key={item.id} className="flex justify-between items-center text-sm border-b border-gray-100 pb-2">
                      <span className="font-medium text-gray-800">{item.quantity}x {item.menu_item.name}</span>
                      <span className="text-gray-500">${(item.menu_item.price * item.quantity).toFixed(2)}</span>
                    </li>
                  ))}
                </ul>
                <div className="flex justify-between items-center mt-3 pt-3 border-t-2 border-gray-100 font-bold text-lg">
                  <span>Total</span>
                  <span>${order.total_price.toFixed(2)}</span>
                </div>
              </div>
            </div>

            {order.status !== 'canceled' && order.status !== 'delivered' && (
              <div className="px-6 py-4 bg-gray-50 border-t border-gray-200 flex flex-wrap gap-3 items-center">
                <span className="text-sm font-medium text-gray-600 mr-2">Update Status & Notify:</span>
                {availableStatuses.map(status => (
                  order.status !== status && (
                    <button
                      key={status}
                      onClick={() => handleStatusChange(order.id, status)}
                      className="px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-100 transition shadow-sm uppercase"
                    >
                      {status}
                    </button>
                  )
                ))}
                
                <div className="flex-grow"></div>
                
                <button
                  onClick={() => handleCancel(order.id)}
                  className="px-4 py-2 bg-red-100 text-red-700 border border-red-200 rounded-lg text-sm font-medium hover:bg-red-200 transition"
                >
                  Cancel Order
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default OrderManagement;
