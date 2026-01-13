import boto3
import json

client.create_bucket(
    Bucket='creativeflow-docs-matthieu',
    CreateBucketConfiguration={
        'LocationConstraint': 'eu-west-3'
   }
)


folders = [
    'uploads/drafts/',
    'uploads/final/',
    'uploads/client-assets/',
    'app-logs/',
]

for folder in folders:
    client.put_object(
        Bucket='creativeflow-docs-matthieu',
        Key=folder
    )
    print(f"Dossier {folder} cree")




 # Client IAM
iam = boto3.client('iam')

 # Lire le fichier developer-policy.json
with open('developer-policy.json', 'r') as f:
     #developer_policy = json.load(f)

 # Creer la policy Developer
iam.create_policy(
     PolicyName='CreativeFlowDeveloperPolicy',
     PolicyDocument=json.dumps(developer_policy),
     Description='Acces complet au bucket CreativeFlow'
 )
print("Policy Developer cree")


# Lire le fichier contributor-policy.json
with open('contributor-policy.json', 'r') as f:
    contributor_policy = json.load(f)

# Creer la policy Developer
iam.create_policy(
    PolicyName='CreativeFlowcontributorPolicy',
    PolicyDocument=json.dumps(contributor_policy),
    Description='Acces complet au bucket CreativeFlow'
)
print('Policy Contributor cree')


# Lire la trust policy
with open('trust-policy.json', 'r') as f:
    trust_policy = json.load(f)

# Creer le role Developer
iam.create_role(
    RoleName='CreativeFlowDeveloperRole',
    AssumeRolePolicyDocument=json.dumps(trust_policy),
    Description='Role developpeurs CreativeFlow'
)
print("Role Developer cree")

#Creer le role Contributor 

iam.create_role(
    RoleName='CreativeFlowContributorRole',
    AssumeRolePolicyDocument=json.dumps(trust_policy),
    Description='Role Contributeur Creative Flow'
)

print("Role Contributeur creer")

#Attacher une policy a un role
iam.attach_role_policy(
   RoleName='CreativeFlowDeveloperRole',
    PolicyArn='arn:aws:iam::724166962530:policy/CreativeFlowDeveloperPolicy',
)
print("policy developer ok" )


iam.attach_role_policy(
    RoleName='CreativeFlowContributorRole',
     PolicyArn='arn:aws:iam::724166962530:policy/CreativeFlowcontributorPolicy',
)
print('policy Contributeur Ok')


iam.create_instance_profile(
    InstanceProfileName='CreativeFlowDeveloperProfile'
)
print('Instance Profile Cree')

iam.add_role_to_instance_profile(
    InstanceProfileName='CreativeFlowDeveloperProfile',
    RoleName='CreativeFlowDeveloperRole'
)
print('Role ajouté au profile')

# Client EC2
ec2 = boto3.client('ec2')

# Creer le security group
sg = ec2.create_security_group(
    GroupName='CreativeFlowSG',
    Description='Security Group pour CreativeFlow'
)
print(f"Security Group cree: {sg['GroupId']}")

# Autoriser SSH (port 22)
ec2.authorize_security_group_ingress(
    GroupName='CreativeFlowSG',
    IpProtocol='tcp',
    FromPort=22,
    ToPort=22,
    CidrIp='0.0.0.0/0'
)
print("Port 22 (SSH) ouvert")

# Autoriser Flask (port 5000)
ec2.authorize_security_group_ingress(
    GroupName='CreativeFlowSG',
    IpProtocol='tcp',
    FromPort=5000,
    ToPort=5000,
    CidrIp='0.0.0.0/0'
)
print("Port 5000 (Flask) ouvert")

ec2 = boto3.client('ec2')

# Creer la cle SSH
key = ec2.create_key_pair(KeyName='creativeflow-key')
print("Cle SSH creee")

# Sauvegarder la cle dans un fichier
with open('creativeflow-key.pem', 'w') as f:
    f.write(key['KeyMaterial'])
print("Cle sauvegardee dans creativeflow-key.pem")

ec2 = boto3.client('ec2')

# Lancer l'instance
instance = ec2.run_instances(
    ImageId='ami-0f95dedaf2f938d49',
    InstanceType='t3.micro',
    KeyName='creativeflow-key',
    SecurityGroups=['CreativeFlowSG'],
    IamInstanceProfile={'Name': 'CreativeFlowDeveloperProfile'},
    MinCount=1,
    MaxCount=1,
    TagSpecifications=[
        {
            'ResourceType': 'instance',
            'Tags': [{'Key': 'Name', 'Value': 'CreativeFlow-Server'}]
        }
    ]
)

instance_id = instance['Instances'][0]['InstanceId']
print(f"Instance lancee: {instance_id}")