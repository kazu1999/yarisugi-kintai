import type { APIGatewayProxyHandlerV2 } from 'aws-lambda';
import { DynamoDBClient, PutItemCommand, GetItemCommand } from '@aws-sdk/client-dynamodb';
import { marshall, unmarshall } from '@aws-sdk/util-dynamodb';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import { v4 as uuid } from 'uuid';

const ddb = new DynamoDBClient({});
const USERS_TABLE = process.env.USERS_TABLE!;
const JWT_SECRET = process.env.JWT_SECRET!;

export const register: APIGatewayProxyHandlerV2 = async (event) => {
  try {
    const body = JSON.parse(event.body || '{}');
    const { name, email, password, role } = body;
    if (!name || !email || !password) {
      return { statusCode: 400, body: JSON.stringify({ message: 'name, email, password required' }) };
    }
    const userId = uuid();
    const passwordHash = await bcrypt.hash(password, 10);
    const userRole = role === 'admin' ? 'admin' : 'user';
    await ddb.send(new PutItemCommand({
      TableName: USERS_TABLE,
      Item: marshall({ email, userId, name, passwordHash, role: userRole, createdAt: new Date().toISOString() })
    }));
    return { statusCode: 201, body: JSON.stringify({ userId, email, role: userRole }) };
  } catch (e: any) {
    return { statusCode: 500, body: JSON.stringify({ message: e.message }) };
  }
};

export const login: APIGatewayProxyHandlerV2 = async (event) => {
  try {
    const body = JSON.parse(event.body || '{}');
    const { email, password } = body;
    if (!email || !password) {
      return { statusCode: 400, body: JSON.stringify({ message: 'email, password required' }) };
    }
    const res = await ddb.send(new GetItemCommand({
      TableName: USERS_TABLE,
      Key: marshall({ email })
    }));
    if (!res.Item) return { statusCode: 401, body: JSON.stringify({ message: 'invalid credentials' }) };
    const user = unmarshall(res.Item);
    const ok = await bcrypt.compare(password, user.passwordHash);
    if (!ok) return { statusCode: 401, body: JSON.stringify({ message: 'invalid credentials' }) };
    const token = jwt.sign({ sub: user.userId, name: user.name, email: user.email, role: user.role || 'user' }, JWT_SECRET, { expiresIn: '12h' });
    return { statusCode: 200, body: JSON.stringify({ token }) };
  } catch (e: any) {
    return { statusCode: 500, body: JSON.stringify({ message: e.message }) };
  }
};
