        require('dotenv').config();
        const express = require('express');
        const mongoose = require('mongoose');
        const bodyParser = require('body-parser');

        const Razorpay = require('razorpay');
        const razorpay = new Razorpay({
            key_id: process.env.RAZORPAY_KEY_ID,
            key_secret: process.env.RAZORPAY_KEY_SECRET
        });

        const app = express();
        app.use(bodyParser.json());

        const cors = require('cors');
        app.use(cors({
            origin: 'http://127.0.0.1:5500'
        }));
        


        // Connect to MongoDB
        mongoose.connect('mongodb://localhost:27017/serviceApp');

        // Define a simple route
        app.get('/', (req, res) => {
            res.send('Hello World!');
        });

        // Start the server
        const PORT = process.env.PORT || 4000;
        console.log('About to start the server...');
        app.listen(PORT, () => {
            console.log(`Server running on port ${PORT}`);
        });

        const userRoutes = require('./routes/user_routes');
        const agentRoutes = require('./routes/agent_routes');
        const requestRoutes = require('./routes/request_routes')(razorpay);

        app.use('/users', userRoutes);
        app.use('/agents', agentRoutes);
        app.use('/requests', requestRoutes);
