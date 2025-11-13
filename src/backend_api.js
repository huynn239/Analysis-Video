const express = require('express');
const axios = require('axios');
const cors = require('cors');

const app = express();
app.use(express.json());
app.use(cors());

const API_V2_URL = 'http://localhost:8080/extract';
const GROQ_KEY = process.env.GROQ_KEY || 'YOUR_GROQ_KEY_HERE';
const YOUTUBE_API_KEY = process.env.YOUTUBE_API_KEY || 'YOUR_YOUTUBE_API_KEY_HERE';

app.post('/api/process-video', async (req, res) => {
    try {
        const { url } = req.body;

        if (!url) {
            return res.status(400).json({ error: 'URL is required' });
        }

        console.log(`Processing: ${url}`);

        // Call api_v2.py directly
        const response = await axios.post(API_V2_URL, {
            url,
            groq_key: GROQ_KEY,
            youtube_api_key: YOUTUBE_API_KEY
        }, {
            timeout: 300000
        });

        console.log('Success!');
        res.json(response.data);

    } catch (error) {
        console.error('Error:', error.message);
        res.status(500).json({ 
            error: 'Processing failed', 
            message: error.message 
        });
    }
});

app.get('/health', (req, res) => {
    res.json({ status: 'ok' });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Backend API running on port ${PORT}`);
});
