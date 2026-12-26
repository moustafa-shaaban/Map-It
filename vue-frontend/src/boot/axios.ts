import { defineBoot } from "#q-app";
import axios from "axios";
import { client } from '@/api/client/client.gen';
import axiosClient from '@/api';

const api = axios.create({ baseURL: "http://127.0.0.1:8000/" });

export default defineBoot(() => {
  client.setConfig({
    axios: axiosClient,
    baseURL: 'http://localhost:8000',
  })
});

export { api };
