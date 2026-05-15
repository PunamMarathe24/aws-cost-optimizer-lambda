import boto3

ec2 = boto3.client('ec2')
cloudwatch = boto3.client('cloudwatch')

def lambda_handler(event, context):
    instances = ec2.describe_instances()

    for reservation in instances['Reservations']:
        for instance in reservation['Instances']:
            instance_id = instance['InstanceId']

            metrics = cloudwatch.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName='CPUUtilization',
                Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
                StartTime='2024-01-01T00:00:00Z',
                EndTime='2024-01-01T01:00:00Z',
                Period=3600,
                Statistics=['Average']
            )

            if metrics['Datapoints']:
                cpu = metrics['Datapoints'][0]['Average']

                if cpu < 5:
                    ec2.stop_instances(InstanceIds=[instance_id])
                    print(f"Stopped {instance_id} due to low usage")

    return "Done"
