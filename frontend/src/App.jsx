import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE_URL = import.meta.env.VITE_API_URL || 
  (process.env.NODE_ENV === 'production' 
    ? 'https://quick-task-manager.onrender.com' // Use your Render URL in production
    : 'http://localhost:8000'); // Use localhost in development

function App() {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  // Form states
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    priority: 'Low'
  });

  // Fetch tasks on component mount
  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/api/tasks`);
      setTasks(response.data.tasks);
      setError('');
    } catch (err) {
      setError('Failed to fetch tasks. Please make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const resetForm = () => {
    setFormData({
      title: '',
      description: '',
      priority: 'Low'
    });
    setEditingTask(null);
    setShowForm(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.title.trim()) {
      setError('Task title is required');
      return;
    }

    try {
      setLoading(true);
      setError('');
      
      if (editingTask) {
        // Update existing task
        await axios.put(`${API_BASE_URL}/api/tasks/${editingTask.id}`, formData);
        setSuccess('Task updated successfully!');
      } else {
        // Create new task
        await axios.post(`${API_BASE_URL}/api/tasks`, formData);
        setSuccess('Task created successfully!');
      }
      
      resetForm();
      fetchTasks();
    } catch (err) {
      if (err.response) {
        setError(err.response.data.detail || 'An error occurred');
      } else {
        setError('Unable to connect to the server');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (task) => {
    setFormData({
      title: task.title,
      description: task.description || '',
      priority: task.priority
    });
    setEditingTask(task);
    setShowForm(true);
    setError('');
  };

  const handleDelete = async (taskId) => {
    if (!window.confirm('Are you sure you want to delete this task?')) {
      return;
    }

    try {
      setLoading(true);
      await axios.delete(`${API_BASE_URL}/api/tasks/${taskId}`);
      setSuccess('Task deleted successfully!');
      fetchTasks();
    } catch (err) {
      setError('Failed to delete task');
    } finally {
      setLoading(false);
    }
  };

  const handleToggleComplete = async (taskId) => {
    try {
      setLoading(true);
      await axios.patch(`${API_BASE_URL}/api/tasks/${taskId}/toggle`);
      setSuccess('Task status updated!');
      fetchTasks();
    } catch (err) {
      setError('Failed to update task status');
    } finally {
      setLoading(false);
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'High': return '#ef4444';
      case 'Medium': return '#f59e0b';
      case 'Low': return '#10b981';
      default: return '#6b7280';
    }
  };

  const getPriorityEmoji = (priority) => {
    switch (priority) {
      case 'High': return '🔴';
      case 'Medium': return '🟡';
      case 'Low': return '🟢';
      default: return '⚪';
    }
  };

  const completedTasks = tasks.filter(task => task.completed).length;
  const totalTasks = tasks.length;

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
      paddingBottom: '4rem'
    }}>
      {/* Header */}
      <header style={{
        background: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(10px)',
        color: '#1a202c',
        padding: '3rem 1rem',
        textAlign: 'center',
        boxShadow: '0 10px 30px rgba(0, 0, 0, 0.1)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.3)'
      }}>
        <div style={{
          maxWidth: '1000px',
          margin: '0 auto'
        }}>
          <div style={{
            fontSize: '3.5rem',
            marginBottom: '0.5rem'
          }}>
            ✅
          </div>
          <h1 style={{
            fontSize: '3rem',
            fontWeight: '800',
            margin: '0',
            marginBottom: '0.75rem',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            backgroundClip: 'text',
            letterSpacing: '-0.02em'
          }}>
            Quick Task Manager
          </h1>
          <p style={{
            fontSize: '1.25rem',
            color: '#4a5568',
            margin: '0',
            fontWeight: '400',
            letterSpacing: '0.01em'
          }}>
            Stay organized and productive with your tasks
          </p>
          
          {/* Task Counter */}
          <div style={{
            background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)',
            padding: '1rem 1.5rem',
            borderRadius: '12px',
            border: '1px solid rgba(148, 163, 184, 0.2)',
            boxShadow: '0 4px 12px rgba(148, 163, 184, 0.15)',
            marginTop: '2rem',
            textAlign: 'center'
          }}>
            <div style={{
              fontSize: '1.25rem',
              fontWeight: '700',
              color: '#1e293b',
              marginBottom: '0.25rem'
            }}>
              {totalTasks} tasks, {completedTasks} completed
            </div>
            <div style={{
              fontSize: '0.875rem',
              color: '#64748b',
              fontWeight: '500'
            }}>
              {totalTasks > 0 ? `${Math.round((completedTasks / totalTasks) * 100)}% complete` : 'No tasks yet'}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main style={{
        maxWidth: '1000px',
        margin: '0 auto',
        padding: '2rem 1rem'
      }}>
        {/* Action Buttons */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '2rem',
          flexWrap: 'wrap',
          gap: '1rem'
        }}>
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
            <button
              onClick={() => {
                setShowForm(!showForm);
                if (showForm) resetForm();
              }}
              style={{
                padding: '0.875rem 1.5rem',
                background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                color: 'white',
                border: 'none',
                borderRadius: '12px',
                fontSize: '1rem',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.3s ease',
                boxShadow: '0 4px 12px rgba(16, 185, 129, 0.3)',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}
              onMouseOver={(e) => {
                e.target.style.transform = 'translateY(-2px)';
                e.target.style.boxShadow = '0 6px 20px rgba(16, 185, 129, 0.4)';
              }}
              onMouseOut={(e) => {
                e.target.style.transform = 'translateY(0)';
                e.target.style.boxShadow = '0 4px 12px rgba(16, 185, 129, 0.3)';
              }}
            >
              {showForm ? '❌ Cancel' : '➕ Add Task'}
            </button>
            
            {completedTasks > 0 && (
              <button
                onClick={async () => {
                  if (!window.confirm(`Are you sure you want to clear ${completedTasks} completed task(s)?`)) {
                    return;
                  }
                  
                  try {
                    setLoading(true);
                    const completedTaskIds = tasks.filter(task => task.completed).map(task => task.id);
                    
                    // Delete all completed tasks
                    await Promise.all(
                      completedTaskIds.map(id => axios.delete(`${API_BASE_URL}/api/tasks/${id}`))
                    );
                    
                    setSuccess(`${completedTasks} completed task(s) cleared!`);
                    fetchTasks();
                  } catch (err) {
                    setError('Failed to clear completed tasks');
                  } finally {
                    setLoading(false);
                  }
                }}
                disabled={loading}
                style={{
                  padding: '0.875rem 1.5rem',
                  background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
                  color: 'white',
                  border: 'none',
                  borderRadius: '12px',
                  fontSize: '1rem',
                  fontWeight: '600',
                  cursor: loading ? 'not-allowed' : 'pointer',
                  transition: 'all 0.3s ease',
                  boxShadow: '0 4px 12px rgba(245, 158, 11, 0.3)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem'
                }}
              >
                🗑️ Clear Completed ({completedTasks})
              </button>
            )}
          </div>
          
          <button
            onClick={fetchTasks}
            disabled={loading}
            style={{
              padding: '0.875rem 1.5rem',
              background: loading 
                ? 'linear-gradient(135deg, #94a3b8 0%, #64748b 100%)' 
                : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              color: 'white',
              border: 'none',
              borderRadius: '12px',
              fontSize: '1rem',
              fontWeight: '600',
              cursor: loading ? 'not-allowed' : 'pointer',
              transition: 'all 0.3s ease',
              boxShadow: loading 
                ? '0 4px 12px rgba(148, 163, 184, 0.3)' 
                : '0 4px 12px rgba(102, 126, 234, 0.3)',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem'
            }}
          >
            🔄 Refresh
          </button>
        </div>

        {/* Messages */}
        {error && (
          <div style={{
            backgroundColor: 'rgba(254, 242, 242, 0.95)',
            backdropFilter: 'blur(10px)',
            border: '1px solid rgba(248, 113, 113, 0.3)',
            color: '#dc2626',
            padding: '1.25rem',
            borderRadius: '12px',
            marginBottom: '2rem',
            boxShadow: '0 4px 12px rgba(220, 38, 38, 0.1)',
            animation: 'fadeIn 0.3s ease-in-out'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <span style={{ fontSize: '1.5rem' }}>⚠️</span>
              <p style={{ margin: '0', fontSize: '0.9375rem', fontWeight: '500' }}>{error}</p>
            </div>
          </div>
        )}

        {success && (
          <div style={{
            backgroundColor: 'rgba(240, 253, 244, 0.95)',
            backdropFilter: 'blur(10px)',
            border: '1px solid rgba(34, 197, 94, 0.3)',
            color: '#16a34a',
            padding: '1.25rem',
            borderRadius: '12px',
            marginBottom: '2rem',
            boxShadow: '0 4px 12px rgba(22, 163, 74, 0.1)',
            animation: 'fadeIn 0.3s ease-in-out'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <span style={{ fontSize: '1.5rem' }}>✅</span>
              <p style={{ margin: '0', fontSize: '0.9375rem', fontWeight: '500' }}>{success}</p>
            </div>
          </div>
        )}

        {/* Task Form */}
        {showForm && (
          <div style={{
            backgroundColor: 'rgba(255, 255, 255, 0.95)',
            backdropFilter: 'blur(10px)',
            borderRadius: '20px',
            padding: '2.5rem',
            boxShadow: '0 20px 50px rgba(0, 0, 0, 0.15)',
            marginBottom: '2rem',
            border: '1px solid rgba(255, 255, 255, 0.3)',
            animation: 'fadeIn 0.5s ease-in-out'
          }}>
            <h2 style={{
              fontSize: '1.75rem',
              fontWeight: '700',
              marginBottom: '1.5rem',
              color: '#2d3748',
              letterSpacing: '-0.01em'
            }}>
              {editingTask ? 'Edit Task' : 'Create New Task'}
            </h2>
            
            <form onSubmit={handleSubmit} onKeyDown={(e) => {
              if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                e.preventDefault();
                handleSubmit(e);
              }
            }}>
              <div style={{ marginBottom: '1.5rem' }}>
                <label style={{
                  display: 'block',
                  fontSize: '0.9375rem',
                  fontWeight: '600',
                  color: '#374151',
                  marginBottom: '0.5rem'
                }}>
                  Title *
                </label>
                <input
                  type="text"
                  name="title"
                  value={formData.title}
                  onChange={handleInputChange}
                  placeholder="Enter task title..."
                  required
                  style={{
                    width: '100%',
                    padding: '1rem',
                    border: '2px solid #e2e8f0',
                    borderRadius: '12px',
                    fontSize: '1rem',
                    fontFamily: 'inherit',
                    outline: 'none',
                    transition: 'all 0.3s ease',
                    boxSizing: 'border-box',
                    backgroundColor: '#fafafa'
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = '#667eea';
                    e.target.style.backgroundColor = '#ffffff';
                    e.target.style.boxShadow = '0 0 0 3px rgba(102, 126, 234, 0.1)';
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = '#e2e8f0';
                    e.target.style.backgroundColor = '#fafafa';
                    e.target.style.boxShadow = 'none';
                  }}
                />
              </div>

              <div style={{ marginBottom: '1.5rem' }}>
                <label style={{
                  display: 'block',
                  fontSize: '0.9375rem',
                  fontWeight: '600',
                  color: '#374151',
                  marginBottom: '0.5rem'
                }}>
                  Description
                </label>
                <textarea
                  name="description"
                  value={formData.description}
                  onChange={handleInputChange}
                  placeholder="Enter task description (optional)..."
                  rows={4}
                  style={{
                    width: '100%',
                    padding: '1rem',
                    border: '2px solid #e2e8f0',
                    borderRadius: '12px',
                    fontSize: '1rem',
                    fontFamily: 'inherit',
                    outline: 'none',
                    transition: 'all 0.3s ease',
                    resize: 'vertical',
                    boxSizing: 'border-box',
                    backgroundColor: '#fafafa'
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = '#667eea';
                    e.target.style.backgroundColor = '#ffffff';
                    e.target.style.boxShadow = '0 0 0 3px rgba(102, 126, 234, 0.1)';
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = '#e2e8f0';
                    e.target.style.backgroundColor = '#fafafa';
                    e.target.style.boxShadow = 'none';
                  }}
                />
              </div>

              <div style={{ marginBottom: '2rem' }}>
                <label style={{
                  display: 'block',
                  fontSize: '0.9375rem',
                  fontWeight: '600',
                  color: '#374151',
                  marginBottom: '0.5rem'
                }}>
                  Priority
                </label>
                <select
                  name="priority"
                  value={formData.priority}
                  onChange={handleInputChange}
                  style={{
                    width: '100%',
                    padding: '1rem',
                    border: '2px solid #e2e8f0',
                    borderRadius: '12px',
                    fontSize: '1rem',
                    fontFamily: 'inherit',
                    outline: 'none',
                    transition: 'all 0.3s ease',
                    boxSizing: 'border-box',
                    backgroundColor: '#fafafa',
                    cursor: 'pointer'
                  }}
                  onFocus={(e) => {
                    e.target.style.borderColor = '#667eea';
                    e.target.style.backgroundColor = '#ffffff';
                    e.target.style.boxShadow = '0 0 0 3px rgba(102, 126, 234, 0.1)';
                  }}
                  onBlur={(e) => {
                    e.target.style.borderColor = '#e2e8f0';
                    e.target.style.backgroundColor = '#fafafa';
                    e.target.style.boxShadow = 'none';
                  }}
                >
                  <option value="Low">🟢 Low</option>
                  <option value="Medium">🟡 Medium</option>
                  <option value="High">🔴 High</option>
                </select>
              </div>

              <div style={{
                display: 'flex',
                gap: '1rem',
                justifyContent: 'space-between',
                alignItems: 'center'
              }}>
                <div style={{
                  fontSize: '0.75rem',
                  color: '#9ca3af',
                  fontWeight: '500'
                }}>
                  💡 Tip: Press Ctrl+Enter (or Cmd+Enter on Mac) to submit
                </div>
                <div style={{ display: 'flex', gap: '1rem' }}>
                  <button
                    type="button"
                    onClick={resetForm}
                    style={{
                      padding: '0.875rem 1.5rem',
                      background: 'linear-gradient(135deg, #6b7280 0%, #4b5563 100%)',
                      color: 'white',
                      border: 'none',
                      borderRadius: '12px',
                      fontSize: '1rem',
                      fontWeight: '600',
                      cursor: 'pointer',
                      transition: 'all 0.3s ease',
                      boxShadow: '0 4px 12px rgba(107, 114, 128, 0.3)'
                    }}
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={loading}
                    style={{
                      padding: '0.875rem 1.5rem',
                      background: loading 
                        ? 'linear-gradient(135deg, #94a3b8 0%, #64748b 100%)' 
                        : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                      color: 'white',
                      border: 'none',
                      borderRadius: '12px',
                      fontSize: '1rem',
                      fontWeight: '600',
                      cursor: loading ? 'not-allowed' : 'pointer',
                      transition: 'all 0.3s ease',
                      boxShadow: loading 
                        ? '0 4px 12px rgba(148, 163, 184, 0.3)' 
                        : '0 4px 12px rgba(102, 126, 234, 0.3)'
                    }}
                  >
                    {loading ? 'Saving...' : (editingTask ? 'Update Task' : 'Create Task')}
                  </button>
                </div>
              </div>
            </form>
          </div>
        )}

        {/* Tasks List */}
        <div style={{
          backgroundColor: 'rgba(255, 255, 255, 0.95)',
          backdropFilter: 'blur(10px)',
          borderRadius: '20px',
          padding: '2.5rem',
          boxShadow: '0 20px 50px rgba(0, 0, 0, 0.15)',
          border: '1px solid rgba(255, 255, 255, 0.3)'
        }}>
          <h2 style={{
            fontSize: '1.75rem',
            fontWeight: '700',
            marginBottom: '1.5rem',
            color: '#2d3748',
            letterSpacing: '-0.01em'
          }}>
            Your Tasks ({totalTasks})
          </h2>

          {loading && !tasks.length ? (
            <div style={{
              textAlign: 'center',
              padding: '3rem',
              color: '#6b7280'
            }}>
              <div style={{
                width: '40px',
                height: '40px',
                border: '3px solid #e5e7eb',
                borderTop: '3px solid #667eea',
                borderRadius: '50%',
                animation: 'spin 1s linear infinite',
                margin: '0 auto 1rem'
              }}></div>
              <p>Loading tasks...</p>
            </div>
          ) : tasks.length === 0 ? (
            <div style={{
              textAlign: 'center',
              padding: '4rem 2rem',
              color: '#6b7280'
            }}>
              <div style={{ 
                fontSize: '4rem', 
                marginBottom: '1.5rem',
                opacity: 0.6
              }}>
                📝
              </div>
              <h3 style={{ 
                margin: '0 0 1rem', 
                fontSize: '1.5rem', 
                fontWeight: '700',
                color: '#374151'
              }}>
                Ready to get things done?
              </h3>
              <p style={{ 
                margin: '0 auto 2rem', 
                fontSize: '1rem',
                lineHeight: '1.6',
                maxWidth: '400px'
              }}>
                Create your first task to start organizing your work and boost your productivity!
              </p>
              <button
                onClick={() => setShowForm(true)}
                style={{
                  padding: '1rem 2rem',
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  color: 'white',
                  border: 'none',
                  borderRadius: '12px',
                  fontSize: '1rem',
                  fontWeight: '600',
                  cursor: 'pointer',
                  transition: 'all 0.3s ease',
                  boxShadow: '0 4px 12px rgba(102, 126, 234, 0.3)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  margin: '0 auto'
                }}
                onMouseOver={(e) => {
                  e.target.style.transform = 'translateY(-2px)';
                  e.target.style.boxShadow = '0 6px 20px rgba(102, 126, 234, 0.4)';
                }}
                onMouseOut={(e) => {
                  e.target.style.transform = 'translateY(0)';
                  e.target.style.boxShadow = '0 4px 12px rgba(102, 126, 234, 0.3)';
                }}
              >
                ➕ Create Your First Task
              </button>
            </div>
          ) : (
            <div style={{
              display: 'grid',
              gap: '1rem'
            }}>
              {tasks.map((task) => (
                <div
                  key={task.id}
                  style={{
                    background: task.completed 
                      ? 'linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%)'
                      : 'linear-gradient(135deg, #ffffff 0%, #f9fafb 100%)',
                    border: `2px solid ${task.completed ? '#d1d5db' : '#e5e7eb'}`,
                    borderRadius: '16px',
                    padding: '1.5rem',
                    transition: 'all 0.3s ease',
                    opacity: task.completed ? 0.7 : 1,
                    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.05)'
                  }}
                  onMouseEnter={(e) => {
                    if (!task.completed) {
                      e.currentTarget.style.transform = 'translateY(-2px)';
                      e.currentTarget.style.boxShadow = '0 8px 20px rgba(0, 0, 0, 0.1)';
                    }
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.05)';
                  }}
                >
                  <div style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '1rem'
                  }}>
                    {/* Checkbox */}
                    <button
                      onClick={() => handleToggleComplete(task.id)}
                      disabled={loading}
                      style={{
                        width: '24px',
                        height: '24px',
                        borderRadius: '6px',
                        border: `2px solid ${task.completed ? '#10b981' : '#d1d5db'}`,
                        background: task.completed ? '#10b981' : 'transparent',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '14px',
                        color: 'white',
                        transition: 'all 0.3s ease',
                        flexShrink: 0,
                        marginTop: '2px'
                      }}
                    >
                      {task.completed && '✓'}
                    </button>

                    {/* Task Content */}
                    <div style={{ flex: 1 }}>
                      <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        marginBottom: '0.5rem',
                        flexWrap: 'wrap'
                      }}>
                        <h3 style={{
                          margin: '0',
                          fontSize: '1.125rem',
                          fontWeight: '600',
                          color: task.completed ? '#6b7280' : '#1f2937',
                          textDecoration: task.completed ? 'line-through' : 'none',
                          flex: 1,
                          minWidth: '200px'
                        }}>
                          {task.title}
                        </h3>
                        
                        <div style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: '0.5rem',
                          padding: '0.25rem 0.75rem',
                          background: `linear-gradient(135deg, ${getPriorityColor(task.priority)}20 0%, ${getPriorityColor(task.priority)}10 100%)`,
                          borderRadius: '8px',
                          border: `1px solid ${getPriorityColor(task.priority)}30`,
                          fontSize: '0.75rem',
                          fontWeight: '600',
                          color: getPriorityColor(task.priority)
                        }}>
                          <span>{getPriorityEmoji(task.priority)}</span>
                          {task.priority}
                        </div>
                      </div>

                      {task.description && (
                        <p style={{
                          margin: '0 0 1rem',
                          fontSize: '0.9375rem',
                          color: task.completed ? '#9ca3af' : '#6b7280',
                          lineHeight: '1.5'
                        }}>
                          {task.description}
                        </p>
                      )}

                      <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem',
                        fontSize: '0.75rem',
                        color: '#9ca3af',
                        marginBottom: '1rem'
                      }}>
                        <span>📅</span>
                        <span>Created: {new Date(task.created_at).toLocaleDateString()}</span>
                      </div>

                      {/* Action Buttons */}
                      <div style={{
                        display: 'flex',
                        gap: '0.5rem',
                        flexWrap: 'wrap'
                      }}>
                        <button
                          onClick={() => handleEdit(task)}
                          disabled={loading}
                          style={{
                            padding: '0.5rem 1rem',
                            background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                            color: 'white',
                            border: 'none',
                            borderRadius: '8px',
                            fontSize: '0.875rem',
                            fontWeight: '500',
                            cursor: 'pointer',
                            transition: 'all 0.3s ease',
                            boxShadow: '0 2px 8px rgba(59, 130, 246, 0.3)'
                          }}
                        >
                          ✏️ Edit
                        </button>
                        
                        <button
                          onClick={() => handleDelete(task.id)}
                          disabled={loading}
                          style={{
                            padding: '0.5rem 1rem',
                            background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
                            color: 'white',
                            border: 'none',
                            borderRadius: '8px',
                            fontSize: '0.875rem',
                            fontWeight: '500',
                            cursor: 'pointer',
                            transition: 'all 0.3s ease',
                            boxShadow: '0 2px 8px rgba(239, 68, 68, 0.3)'
                          }}
                        >
                          🗑️ Delete
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer style={{
        background: 'rgba(255, 255, 255, 0.1)',
        backdropFilter: 'blur(10px)',
        color: 'white',
        padding: '2.5rem 1rem',
        textAlign: 'center',
        marginTop: '4rem',
        borderTop: '1px solid rgba(255, 255, 255, 0.2)'
      }}>
        <div style={{
          maxWidth: '1000px',
          margin: '0 auto'
        }}>
          <div style={{
            fontSize: '1.5rem',
            marginBottom: '1rem'
          }}>
            ✅
          </div>
          <p style={{
            margin: '0',
            marginBottom: '0.5rem',
            fontSize: '1rem',
            fontWeight: '600',
            letterSpacing: '0.01em'
          }}>
            Quick Task Manager
          </p>
          <p style={{
            margin: '0',
            opacity: '0.9',
            fontSize: '0.875rem',
            fontWeight: '400'
          }}>
            Built with React & FastAPI • Stay productive and organized
          </p>
        </div>
      </footer>

      {/* CSS Animations */}
      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
        
        @keyframes fadeIn {
          0% { 
            opacity: 0; 
            transform: translateY(20px); 
          }
          100% { 
            opacity: 1; 
            transform: translateY(0); 
          }
        }
        
        @media (max-width: 768px) {
          main {
            padding: 1rem !important;
          }
          
          header h1 {
            font-size: 2.25rem !important;
          }
          
          header p {
            font-size: 1rem !important;
          }
          
          header {
            padding: 2rem 1rem !important;
          }
          
          header > div > div {
            flex-direction: column !important;
            gap: 1rem !important;
          }
        }
        
        @media (max-width: 480px) {
          header h1 {
            font-size: 1.875rem !important;
          }
          
          main > div {
            padding: 1.5rem !important;
          }
        }
        
        /* Smooth scrolling */
        html {
          scroll-behavior: smooth;
        }
        
        /* Selection color */
        ::selection {
          background-color: rgba(102, 126, 234, 0.3);
          color: inherit;
        }
      `}</style>
    </div>
  );
}

export default App;