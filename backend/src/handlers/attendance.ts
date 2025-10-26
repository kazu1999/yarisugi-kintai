import type { APIGatewayProxyHandlerV2, APIGatewayProxyEventV2 } from 'aws-lambda';
import { DynamoDBClient, PutItemCommand, QueryCommand, DeleteItemCommand } from '@aws-sdk/client-dynamodb';
import { marshall, unmarshall } from '@aws-sdk/util-dynamodb';
import jwt from 'jsonwebtoken'

const ddb = new DynamoDBClient({});
const ATTENDANCE_TABLE = process.env.ATTENDANCE_TABLE!;
const JWT_SECRET = process.env.JWT_SECRET!;

function getIdentifierFromAuth(event: any): string | null {
  const auth = event.headers?.authorization || event.headers?.Authorization
  if (!auth || !auth.startsWith('Bearer ')) return null
  try {
    const payload = jwt.verify(auth.slice(7), JWT_SECRET) as any
    return payload.email || payload.sub || null
  } catch {
    return null
  }
}

export const handler: APIGatewayProxyHandlerV2 = async (event: APIGatewayProxyEventV2) => {
  try {
    const method = event.requestContext?.http?.method;
    if (method === 'GET') {
      const identifier =
        getIdentifierFromAuth(event) ||
        event.queryStringParameters?.email ||
        event.queryStringParameters?.userId;
      const month = event.queryStringParameters?.month; // YYYY-MM
      if (!identifier || !month) return { statusCode: 400, body: JSON.stringify({ message: 'auth token (or email), and month required' }) };
      const res = await ddb.send(new QueryCommand({
        TableName: ATTENDANCE_TABLE,
        KeyConditionExpression: '#u = :u AND begins_with(#d, :m) ',
        ExpressionAttributeNames: { '#u': 'userId', '#d': 'date' },
        ExpressionAttributeValues: { ':u': { S: identifier }, ':m': { S: month } }
      }));
      const items = (res.Items || []).map((it) => unmarshall(it));
      return { statusCode: 200, body: JSON.stringify(items) };
    }
    if (method === 'POST') {
      const identifier = getIdentifierFromAuth(event)
      if (!identifier) return { statusCode: 401, body: JSON.stringify({ message: 'unauthorized' }) }
      const body = JSON.parse(event.body || '{}');
      const { siteId, date, shift } = body; // shift: 'day' | 'night'
      if (!siteId || !date || !shift) return { statusCode: 400, body: JSON.stringify({ message: 'siteId, date, shift required' }) };
      await ddb.send(new PutItemCommand({ TableName: ATTENDANCE_TABLE, Item: marshall({ userId: identifier, date, siteId, shift }) }));
      return { statusCode: 201, body: JSON.stringify({ ok: true }) };
    }
    if (method === 'DELETE') {
      const identifier = getIdentifierFromAuth(event)
      if (!identifier) return { statusCode: 401, body: JSON.stringify({ message: 'unauthorized' }) }
      const date = event.queryStringParameters?.date
      if (!date) return { statusCode: 400, body: JSON.stringify({ message: 'date required' }) }
      await ddb.send(new DeleteItemCommand({ TableName: ATTENDANCE_TABLE, Key: marshall({ userId: identifier, date }) }))
      return { statusCode: 204, body: '' }
    }
    return { statusCode: 405, body: JSON.stringify({ message: 'method not allowed' }) };
  } catch (e: any) {
    return { statusCode: 500, body: JSON.stringify({ message: e.message }) };
  }
};
