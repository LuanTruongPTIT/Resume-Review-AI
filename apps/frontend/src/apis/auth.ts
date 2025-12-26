import { IApiResponse } from "../interfaces/api-response";
import axiosInstance from "../utils/axios";

interface RegisterParams {
  firstName: string
  lastName: string
  email: string;
  password: string;
}
const prefix = '/api/v1/auth';
export const register = async (params: RegisterParams): Promise<IApiResponse<string>> => {
  const response = await axiosInstance.post(prefix + '/register', params);
  return response.data;
}