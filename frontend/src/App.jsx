import { useState, useEffect } from 'react';
import './index.css';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

function App() {
  const [rooms, setRooms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedRoom, setSelectedRoom] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // Form State
  const [studentId, setStudentId] = useState('');
  const [actionLoading, setActionLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });

  useEffect(() => {
    fetchRooms();
  }, []);

  const fetchRooms = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/rooms/available/`);
      const data = await response.json();
      setRooms(data);
    } catch (error) {
      console.error("Failed to fetch rooms:", error);
    } finally {
      setLoading(false);
    }
  };

  const openBookingModal = (room) => {
    setSelectedRoom(room);
    setIsModalOpen(true);
    setMessage({ type: '', text: '' });
  };

  const closeBookingModal = () => {
    setIsModalOpen(false);
    setSelectedRoom(null);
    setStudentId('');
  };

  const handleAction = async (actionType) => {
    if (!studentId) {
      setMessage({ type: 'error', text: 'Please enter your Student ID.' });
      return;
    }

    setActionLoading(true);
    setMessage({ type: '', text: '' });

    const endpoint = actionType === 'allocate' ? '/allocate/' : '/waitlist/join/';
    const payload = actionType === 'allocate'
      ? { student_id: studentId, room_id: selectedRoom.room_id, academic_year: '2023/2024' }
      : { student_id: studentId, academic_year: '2023/2024' };

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (response.ok) {
        setMessage({
          type: 'success',
          text: actionType === 'allocate' ? 'Room booked successfully!' : 'Successfully joined the waitlist!'
        });
        fetchRooms(); // Refresh the list
        setTimeout(() => closeBookingModal(), 2000);
      } else {
        setMessage({ type: 'error', text: data.error || 'An error occurred.' });
      }
    } catch (err) {
      setMessage({ type: 'error', text: 'Network connection failed.' });
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="header animate-fade-in">
        <h1 className="text-gradient">Student Housing Portal</h1>
        <p>Real-time room availability and fair-access allocation system.</p>
      </header>

      <main>
        {loading ? (
          <div style={{ textAlign: 'center', color: 'var(--text-muted)' }}>Loading available rooms...</div>
        ) : (
          <div className="room-grid">
            {rooms.length === 0 ? (
              <div style={{ textAlign: 'center', gridColumn: '1 / -1', color: 'var(--text-muted)' }}>
                No rooms currently available. Join the waitlist to be notified when space opens up.
              </div>
            ) : (
              rooms.map((room) => (
                <div key={room.room_id} className="glass-panel room-card animate-fade-in" onClick={() => openBookingModal(room)}>
                  {room.hostel_image && (
                    <div
                      className="room-image"
                      style={{
                        backgroundImage: `url(${room.hostel_image})`,
                        height: '140px',
                        backgroundSize: 'cover',
                        backgroundPosition: 'center',
                        margin: '-24px -24px 16px -24px',
                        borderTopLeftRadius: '16px',
                        borderTopRightRadius: '16px',
                        opacity: 0.8
                      }}
                    />
                  )}
                  <div className="room-header">
                    <span className="room-hostel">{room.hostel_name}</span>
                    <span className="room-number">No. {room.room_number}</span>
                  </div>

                  <div className="room-stats">
                    <div className="stat-box">
                      <div className="stat-value">{room.bed_capacity - room.current_occupancy}</div>
                      <div className="stat-label">Beds Left</div>
                    </div>
                    <div className="stat-box">
                      <div className="stat-value">{room.current_occupancy} / {room.bed_capacity}</div>
                      <div className="stat-label">Occupancy</div>
                    </div>
                  </div>

                  <div className="status-indicator">
                    <span className="dot dot-available"></span>
                    Available for Booking
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </main>

      {/* Glassmorphism Booking Modal Overlay */}
      <div className={`modal-overlay ${isModalOpen ? 'active' : ''}`}>
        <div className="glass-panel modal-content">
          {selectedRoom && (
            <>
              <div className="modal-header">
                <h2 className="text-gradient modal-title">Book Room {selectedRoom.room_number}</h2>
                <p className="modal-subtitle">{selectedRoom.hostel_name}</p>
              </div>

              <div className="input-group">
                <label className="input-label" htmlFor="studentId">Student ID Roll Number</label>
                <input
                  type="text"
                  id="studentId"
                  className="form-input"
                  placeholder="e.g. S001"
                  value={studentId}
                  onChange={(e) => setStudentId(e.target.value)}
                  disabled={actionLoading}
                />
              </div>

              {message.text && (
                <div style={{
                  padding: '12px',
                  borderRadius: '8px',
                  marginBottom: '16px',
                  backgroundColor: message.type === 'error' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(16, 185, 129, 0.1)',
                  color: message.type === 'error' ? 'var(--status-error)' : 'var(--status-success)',
                  border: `1px solid ${message.type === 'error' ? 'rgba(239, 68, 68, 0.2)' : 'rgba(16, 185, 129, 0.2)'}`
                }}>
                  {message.text}
                </div>
              )}

              <div className="modal-actions">
                <button
                  className="btn btn-secondary"
                  onClick={closeBookingModal}
                  disabled={actionLoading}
                >
                  Cancel
                </button>
                <button
                  className="btn btn-secondary"
                  onClick={() => handleAction('waitlist')}
                  disabled={actionLoading}
                  style={{ color: 'var(--status-warning)' }}
                >
                  Join Waitlist
                </button>
                <button
                  className="btn btn-primary"
                  onClick={() => handleAction('allocate')}
                  disabled={actionLoading}
                >
                  {actionLoading ? 'Processing...' : 'Confirm Booking'}
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
