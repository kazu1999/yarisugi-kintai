import type { APIGatewayProxyHandlerV2 } from 'aws-lambda';
import { DynamoDBClient, PutItemCommand, ScanCommand, DeleteItemCommand } from '@aws-sdk/client-dynamodb';
import { marshall, unmarshall } from '@aws-sdk/util-dynamodb';
import { v4 as uuid } from 'uuid';
import jwt from 'jsonwebtoken';

const ddb = new DynamoDBClient({});
const SITES_TABLE = process.env.SITES_TABLE!;
const JWT_SECRET = process.env.JWT_SECRET!;

function requireAdmin(event: any) {
  const auth = event.headers?.authorization || event.headers?.Authorization;
  if (!auth?.startsWith('Bearer ')) return false;
  const token = auth.slice(7);
  try {
    const payload = jwt.verify(token, JWT_SECRET) as any;
    return payload.role === 'admin';
  } catch {
    return false;
  }
}

export const handler: APIGatewayProxyHandlerV2 = async (event) => {
  try {
    const method = event.requestContext.http.method;
    if (method === 'GET') {
      const res = await ddb.send(new ScanCommand({ TableName: SITES_TABLE }));
      const items = (res.Items || []).map((it) => unmarshall(it));
      return { statusCode: 200, body: JSON.stringify(items) };
    }
    if (method === 'POST') {
      if (!requireAdmin(event)) return { statusCode: 403, body: JSON.stringify({ message: 'forbidden' }) };
      const body = JSON.parse(event.body || '{}');
      const siteId = uuid();
      const item = { siteId, name: body.name, dayRate: body.dayRate, nightRate: body.nightRate, createdAt: new Date().toISOString() };
      await ddb.send(new PutItemCommand({ TableName: SITES_TABLE, Item: marshall(item) }));
      return { statusCode: 201, body: JSON.stringify(item) };
    }
    if (method === 'DELETE') {
      if (!requireAdmin(event)) return { statusCode: 403, body: JSON.stringify({ message: 'forbidden' }) };
      const id = event.queryStringParameters?.id;
      if (!id) return { statusCode: 400, body: JSON.stringify({ message: 'id required' }) };
      await ddb.send(new DeleteItemCommand({ TableName: SITES_TABLE, Key: marshall({ siteId: id }) }));
      return { statusCode: 204, body: '' };
    }
    return { statusCode: 405, body: JSON.stringify({ message: 'method not allowed' }) };
  } catch (e: any) {
    return { statusCode: 500, body: JSON.stringify({ message: e.message }) };
  }
};
