export const debugAuth = () => {
  console.log('=== AUTH DEBUG INFO ===');
  console.log('Local Storage Token:', localStorage.getItem('access_token') ? 'Present' : 'Missing');
  console.log('Token Value:', localStorage.getItem('access_token')?.substring(0, 50) + '...');
  
  // Test token with auth service
  const token = localStorage.getItem('access_token');
  if (token) {
    fetch('http://localhost:5001/auth/verify', {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(res => res.json())
    .then(data => {
      console.log('Token Verification:', data.success ? '✅ Valid' : '❌ Invalid');
      console.log('User Data:', data.data?.user);
    })
    .catch(err => console.error('Verification error:', err));
  }
  
  // Test products endpoint
  fetch('http://localhost:5002/products', {
    headers: token ? { 'Authorization': `Bearer ${token}` } : {}
  })
  .then(res => {
    console.log('Products Endpoint Status:', res.status, res.statusText);
    return res.json();
  })
  .then(data => console.log('Products Response:', data))
  .catch(err => console.error('Products error:', err));
};

// Add to window for easy access
if (typeof window !== 'undefined') {
  window.debugAuth = debugAuth;
}