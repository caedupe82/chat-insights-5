import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext(null);

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchCurrentUser = async (authToken) => {
      try {
        console.log('Buscando dados do usuário...');
        const response = await axios.get(`${API}/auth/me`, {
          headers: { Authorization: `Bearer ${authToken}` }
        });
        console.log('Usuário carregado:', response.data);
        setUser(response.data);
      } catch (error) {
        console.error('Erro ao buscar usuário:', error);
        localStorage.removeItem('token');
        setToken(null);
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    const initAuth = async () => {
      const storedToken = localStorage.getItem('token');
      if (storedToken) {
        setToken(storedToken);
        await fetchCurrentUser(storedToken);
      } else {
        setLoading(false);
      }
    };
    
    initAuth();
  }, []);

  const login = async (email, password) => {
    try {
      console.log('Tentando fazer login...', email);
      const response = await axios.post(`${API}/auth/login`, { email, password });
      console.log('Resposta do login:', response.data);
      
      const { access_token, user: userData } = response.data;
      
      // Salva token e dados do usuário
      localStorage.setItem('token', access_token);
      setToken(access_token);
      setUser(userData);
      setLoading(false);
      
      console.log('Login bem-sucedido!');
      return { success: true };
    } catch (error) {
      console.error('Erro no login:', error);
      setLoading(false);
      return {
        success: false,
        message: error.response?.data?.detail || error.message || 'Erro ao fazer login'
      };
    }
  };

  const register = async (userData) => {
    try {
      const response = await axios.post(`${API}/auth/register`, userData);
      return { success: true, data: response.data };
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.detail || 'Erro ao cadastrar'
      };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  const value = {
    user,
    token,
    loading,
    login,
    register,
    logout,
    isAuthenticated: !!token && !!user,
    isAdmin: user?.role === 'admin'
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth deve ser usado dentro de AuthProvider');
  }
  return context;
};

export default AuthContext;