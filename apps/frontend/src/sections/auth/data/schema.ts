import { z } from 'zod';

export const registerSchema = z.object({
  firstName: z.string()
    .min(2, { message: 'FirstName must be at least 2 characters long' })
    .max(50, { message: 'FirstName must be at most 50 characters long' }),
  lastName: z.string()
    .min(2, { message: 'LastName must be at least 2 characters long' })
    .max(50, { message: 'LastName must be at most 50 characters long' }),
  email: z.string().email({ message: 'Invalid email' }),
  password: z.string()
    .min(8, { message: 'Password must be at least 8 characters long' })
    .max(50, { message: 'Password must be at most 50 characters long' }),
})

export type RegisterData = z.infer<typeof registerSchema>;

export const loginSchema = z.object