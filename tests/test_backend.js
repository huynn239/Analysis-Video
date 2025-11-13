const axios = require('axios');

const BACKEND_URL = 'http://localhost:54112/api/process-video';
const GROQ_KEY = process.env.GROQ_KEY || 'YOUR_GROQ_KEY_HERE';
const YOUTUBE_API_KEY = process.env.YOUTUBE_API_KEY || 'YOUR_YOUTUBE_API_KEY_HERE';

async function testBackend() {
    console.log('Testing Backend API...');
    console.log('-'.repeat(60));

    try {
        const response = await axios.post(BACKEND_URL, {
            url: 'https://www.youtube.com/watch?v=X3-R2QOITc4',
            groq_key: GROQ_KEY,
            youtube_api_key: YOUTUBE_API_KEY
        }, {
            timeout: 300000
        });

        console.log('\n✓ Success!');
        console.log('\nResponse:');
        console.log(JSON.stringify(response.data, null, 2));

        // Parse result
        const items = response.data.data || [response.data];
        const item = items[0];

        console.log('\n' + '='.repeat(60));
        console.log('Video ID:', item.video_id);
        console.log('Method:', item.method);
        console.log('Has Subtitle:', item.has_subtitle ? '✓' : '✗');

        if (item.metadata) {
            console.log('\n=== Metadata ===');
            console.log('Title:', item.metadata.title);
            console.log('Channel:', item.metadata.channel);
            console.log('Views:', item.metadata.view_count?.toLocaleString());
        }

        if (item.analysis) {
            console.log('\n=== AI Analysis ===');
            console.log('Summary:', item.analysis.summary);
            console.log('Topics:', item.analysis.topics?.join(', '));
            console.log('Sentiment:', item.analysis.sentiment);
        }

    } catch (error) {
        console.error('\n✗ Error:', error.message);
        if (error.response) {
            console.error('Response:', error.response.data);
        }
    }
}

testBackend();
