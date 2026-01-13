import React, { createContext, useState, useContext, useEffect } from 'react';
import { orderService } from '../services/api';

const CartContext = createContext({});

export const useCart = () => useContext(CartContext);

export const CartProvider = ({ children }) => {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCart();
  }, []);

  const loadCart = async () => {
    try {
      const response = await orderService.getCart();
      setCart(response.data.data.cart);
    } catch (error) {
      // Cart might not exist yet
      setCart(null);
    } finally {
      setLoading(false);
    }
  };

  const addToCart = async (productId, quantity = 1) => {
    try {
      const response = await orderService.addToCart({ product_id: productId, quantity });
      setCart(response.data.data.cart);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data };
    }
  };

  const updateCartItem = async (itemId, quantity) => {
    try {
      const response = await orderService.updateCartItem(itemId, { quantity });
      setCart(response.data.data.cart);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data };
    }
  };

  const removeCartItem = async (itemId) => {
    try {
      await orderService.removeCartItem(itemId);
      await loadCart(); // Reload cart
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data };
    }
  };

  const clearCart = async () => {
    try {
      await orderService.clearCart();
      setCart(null);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data };
    }
  };

  const value = {
    cart,
    loading,
    addToCart,
    updateCartItem,
    removeCartItem,
    clearCart,
    reloadCart: loadCart,
    itemCount: cart?.items?.reduce((total, item) => total + item.quantity, 0) || 0,
    totalAmount: cart?.items?.reduce((total, item) => total + item.total_price, 0) || 0,
  };

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
};
