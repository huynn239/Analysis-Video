const axios = require('axios');

const API_URL = 'http://localhost:8080/extract';
const GROQ_KEY = process.env.GROQ_KEY || 'YOUR_GROQ_KEY_HERE';
const YOUTUBE_API_KEY = process.env.YOUTUBE_API_KEY || 'YOUR_YOUTUBE_API_KEY_HERE';

async function testDirectAPI() {
    console.log('Testing Direct API (api_v2.py)...');
    console.log('-'.repeat(60));

    try {
        const response = await axios.post(API_URL, {
            url: 'https://www.youtube.com/watch?v=StoEyXTg2V8',
            groq_key: GROQ_KEY,
            youtube_api_key: YOUTUBE_API_KEY
        }, {
            timeout: 300000
        });

        console.log('\n✓ Success!');
        
        const result = response.data;

        console.log('\n' + '='.repeat(60));
        console.log('Video ID:', result.video_id);
        console.log('Method:', result.method);
        console.log('Has Subtitle:', result.has_subtitle ? '✓' : '✗');

        if (result.metadata) {
            console.log('\n=== Metadata ===');
            console.log('Title:', result.metadata.title);
            console.log('Channel:', result.metadata.channel);
            console.log('Views:', result.metadata.view_count?.toLocaleString());
            console.log('Duration:', result.metadata.duration + 's');
        }

        if (result.analysis) {
            console.log('\n=== AI Analysis ===');
            console.log('Summary:', result.analysis.summary);
            console.log('Topics:', result.analysis.topics?.join(', '));
            console.log('Sentiment:', result.analysis.sentiment);
            console.log('Category:', result.analysis.category);
        }

        console.log('\n' + '='.repeat(60));
        console.log('✓ API is working perfectly!');

    } catch (error) {
        console.error('\n✗ Error:', error.message);
        if (error.response) {
            console.error('Status:', error.response.status);
            console.error('Data:', error.response.data);
        }
    }
}

testDirectAPI();
